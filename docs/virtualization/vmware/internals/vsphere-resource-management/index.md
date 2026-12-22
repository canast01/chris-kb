---
tags:
  - internals
  - vmware
description: "vSphere resource management controls how CPU and memory are allocated to VMs competing for physical capacity. This page covers the full scheduling model..."
---
# vSphere Resource Management — Scheduling, Reservations, Pools, and NUMA

<div class="kb-summary">
vSphere resource management controls how CPU and memory are allocated to VMs competing for physical capacity. This page covers the full scheduling model: shares, reservations, limits, resource pools, NUMA topology, memory reclamation techniques (ballooning, swapping, compression, TPS), and the operational patterns that prevent noisy-neighbor and capacity cliff problems in production clusters.

*Applies to: vSphere 7.x / 8.x*
</div>

---

## The Resource Scheduling Model

vSphere uses a proportional-share scheduler for CPU and memory. Every VM has three control knobs per resource:

| Control | What it does | Default |
|---|---|---|
| **Reservation** | Hard guarantee — the VM always gets at least this much, even under contention | 0 (none) |
| **Limit** | Hard cap — the VM never gets more than this, even if resources are idle | Unlimited |
| **Shares** | Relative priority when resources are *over-committed*. Only apply under contention | Normal (1,000 per vCPU, and 10 per MB of memory) |

Key operational insight: **shares only matter when the host is overcommitted**. On an idle host all VMs get what they request regardless of share values. Shares become the scheduling currency the moment demand exceeds capacity.

### Share Levels

| Level | CPU shares per vCPU | Memory shares per MB |
|---|---|---|
| Low | 500 | 5 |
| Normal | 1000 | 10 |
| High | 2000 | 20 |
| Custom | User-specified | User-specified |

A 4-vCPU VM at High shares has 4 × 2000 = 8000 CPU shares. A 2-vCPU VM at Normal has 2000. If both VMs want more CPU than the host has, the first can get up to 4 times as much as the second.

---

## CPU Reservations, Limits, and Overhead

### Reservations

A CPU reservation is expressed in MHz (or GHz). When you set a reservation of 2000 MHz on a VM, vCenter will only power on that VM on a host where 2000 MHz of unreserved capacity is available. Other VMs can use reserved CPU while this VM is idle. **Memory is different:** once the VM has used its reserved memory, ESXi doesn't take it back.

```powershell
# Read the current settings first
Get-VM "DB-PROD01" | Get-VMResourceConfiguration |
  Select-Object VM, CpuReservationMhz, CpuLimitMhz, CpuSharesLevel, MemReservationGB, MemLimitGB

# Set a CPU reservation (add -WhatIf to test it first)
Get-VM "DB-PROD01" | Get-VMResourceConfiguration |
  Set-VMResourceConfiguration -CpuReservationMhz 2000

# Find every VM that has a CPU or memory limit. -1 means no limit
Get-VM | Get-VMResourceConfiguration |
  Where-Object { $_.CpuLimitMhz -ne -1 -or $_.MemLimitGB -ne -1 } |
  Select-Object VM, CpuLimitMhz, MemLimitGB
```

**Operational concern:** Excessive reservations fragment capacity. For example, 20 VMs that each reserve 1 GHz take 20 GHz of a 48 GHz host. That's 42% of what the host can promise, even if the VMs are idle. DRS cannot migrate a VM away from a host unless the destination has enough unreserved capacity to satisfy the reservation.

### Limits

CPU limits create hard caps. A VM with a 1000 MHz limit will not run faster than 1000 MHz even if the physical host has spare cycles. Limits are almost never appropriate except for:

- Dev/test VMs that must not impact production
- VMs billing by the CPU-hour where a cap is contractually required
- Throttling a batch job that is known to saturate CPUs

> **Never set CPU limits on production VMs without deliberate intent.** A VM that hits its CPU limit is identical (from an application's perspective) to a host that is 100 % CPU saturated. `%RDY` goes up, because it **includes** the time the VM waits on its limit. Look at `%MLMTD` in esxtop to see that part. If it's above 0, the limit is the cause.

### CPU Ready and %RDY

CPU Ready (`%RDY`) is the share of time a vCPU was ready to run but had to wait for a physical core. **The values below are for one vCPU.** esxtop shows the total for the whole VM, so divide by the number of vCPUs, or press `e` to see each one.

| %RDY value | Interpretation |
|---|---|
| < 5 % | Normal |
| 5–10 % | Moderate contention — investigate |
| > 10 % | Significant contention — remediate |

On the host, run `esxtop` and press `c` for the CPU view. Look at `%RDY`, `%CSTP` and `%MLMTD`.

```powershell
# CPU Ready for the last hour, as a percentage for each vCPU
$vm = Get-VM "APP-01"
Get-Stat -Entity $vm -Stat cpu.ready.summation -Realtime -Instance "" |
  Select-Object Timestamp, @{N='ReadyPctPerVcpu';E={
    [math]::Round($_.Value / ($_.IntervalSecs * 1000) * 100 / $vm.NumCpu, 2) }}
```

vCenter stores Ready time in **milliseconds**, not as a percentage. In a 20-second real-time sample, **1,000 ms is 5%** for one vCPU. See [vSphere Monitoring](../vsphere-monitoring/) for more.

**Co-Stop (%CSTP):** The vCPUs of one VM must run at about the same pace. If some get too far ahead, ESXi stops them until the others catch up. That wait is co-stop. **VMs with more vCPUs than they need have more of it**, and so do VMs with snapshots on slow storage. Extra vCPUs don't make a single-threaded program faster.

---

## Memory Reservations and Overhead

### Memory Overhead

Every VM has a memory overhead that is consumed by ESXi on behalf of the VM — not visible inside the guest OS. This overhead grows with vCPU count and enabled features (vTPM, 3D video, FT).

**There's no fixed number you can use for every VM.** It depends on the vCPUs, memory, devices, hardware version and ESXi version. To see the real value:

- In the vSphere Client, check the VM's memory use on its **Monitor** tab.
- On the host, look in the VM's log for the amount reserved at power-on:

```bash
grep VMMEM /vmfs/volumes/<datastore>/<vm>/vmware.log
```

```text title="What to look for"
Lines with the overhead memory reserved for this VM.
```

When you plan capacity, add up the VMs' memory and their overhead, and **leave room for a host failure**.

Source: [Administering memory resources](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-resource-management-8-0/administering-memory-resources/administering-memory-resources.html).

### Memory Balloon Driver (vmmemctl)

ESXi takes memory back from VMs in steps as free memory runs low:

| Host memory state | What ESXi does |
|---|---|
| High | Nothing. There's enough free memory |
| Clear | Splits large memory pages into small ones, so page sharing can find duplicates |
| Soft | **Ballooning** |
| Hard | **Compression and swapping** |
| Low | Compression and swapping, and it can also stop VMs from taking more memory |

To see the state, run `esxtop`, press `m` and read the top lines. Source: [Broadcom KB 374743](https://knowledge.broadcom.com/external/article/374743).

The **balloon driver** is a VMware Tools kernel module installed inside each guest. ESXi inflates the balloon by asking the driver to allocate memory inside the guest OS. The guest OS is forced to page out its own least-used pages to guest-level swap (pagefile/swapfile). ESXi then reclaims the physical pages holding the balloon and gives them to another VM.

**Key operational points:**

- Ballooning is cooperative — the guest OS chooses what to page out
- A VM with no VMware Tools has no balloon driver — ESXi must use compression or host swap instead (much worse)
- Watch the `mem.vmmemctl.average` counter. If it stays above 0, the host is short of memory, or **the VM or its resource pool has a memory limit**
- Guest applications will see memory pressure (page faults) during ballooning — it is not transparent

### Host Swap (vswp File)

When ballooning is insufficient, ESXi swaps VM pages directly to a `.vswp` file on the datastore. This is the worst-case reclamation path:

- Reading from a datastore is **thousands of times slower** than reading from memory
- A VM hitting host swap will see severe performance degradation
- The `.vswp` file size equals the VM's configured memory minus its memory reservation (reason to set reservations on critical VMs)

On the host, run `esxtop` and press `m`. `MCTLSZ` is the balloon size, `SWCUR` is memory in swap now, and `SWR/s` and `SWW/s` are swap reads and writes.

```powershell
Get-Stat -Entity (Get-VM "DB-PROD01") -Realtime -MaxSamples 15 `
  -Stat mem.vmmemctl.average, mem.swapped.average, mem.swapinRate.average |
  Sort-Object MetricId, Timestamp
```

**Memory in swap doesn't always mean there's a problem now.** Pages can stay in swap long after the shortage ends, until the VM needs them. If `mem.swapinRate.average` is above 0, the VM is being slowed down right now.

The swap file is stored with the VM by default. You can choose a datastore for each host instead, but if other hosts can't see that datastore, vMotion takes longer.

### Transparent Page Sharing (TPS)

TPS scans VM memory pages and deduplicates identical content. Identical pages are merged into a single copy-on-write page, freeing the duplicates. Sharing **between** VMs is off by default for security reasons ([Broadcom KB 323624](https://knowledge.broadcom.com/external/article/323624)). ESXi also uses large pages when it can, and it doesn't share those until memory runs low.

**Current behaviour:**

| TPS scope | Default state | Override |
|---|---|---|
| Intra-VM (within one VM) | Enabled | Always active |
| Inter-VM (across VMs) | Disabled (salted pages) | `Mem.ShareForcedSalting = 0` (not recommended for production) |

---

## Resource Pools

Resource pools allow you to partition cluster or host compute resources into a hierarchy. Each pool has its own shares, reservation, and limit, which apply to the aggregate of all VMs and nested pools within it.

```text
Cluster: PROD-CLUSTER  (total: 96 GHz CPU, 768 GB RAM)
  │
  ├── Resource Pool: GOLD           (reservation: 40 GHz, High shares)
  │     ├── VM: DB-PROD01
  │     └── VM: DB-PROD02
  │
  ├── Resource Pool: SILVER         (reservation: 20 GHz, Normal shares)
  │     ├── VM: APP-PROD01
  │     └── VM: APP-PROD02
  │
  └── Resource Pool: DEV            (reservation: 0, Low shares, limit: 10 GHz)
        ├── VM: DEV-01
        └── VM: DEV-02
```

### Resource Pool Inheritance

- A VM inside a pool cannot receive more than the pool's limit allows, even if the pool has spare capacity
- A pool's reservation is drawn from its parent (cluster or parent pool) — it must not exceed parent available
- Shares at pool level compete with sibling pools; shares at VM level compete within the pool

### Pools and Shares: a Common Trap

A pool gets **one set of shares for everything inside it**. A new pool gets the shares of one VM with 4 vCPUs and 16 GB of memory.

For example, pool GOLD has High shares and 50 VMs. Pool DEV has Low shares and 2 VMs. GOLD gets 4 times as much as DEV, but divides it between 25 times as many VMs. **Each GOLD VM ends up with less than each DEV VM.**

To avoid this:

- **Don't use pools as folders.** Use VM folders or tags to organize VMs.
- Don't put VMs next to pools at the top level. They compete with whole pools for shares.
- Set the shares for the number of VMs, or turn on **Scale Descendant's Shares** (vSphere 7.0 and later).

### Expandable Reservations

This setting is only about **reservations**. It doesn't limit how much CPU or memory the VMs can use.

- **On (default):** if the pool has no reservation left for a VM, it borrows from its parent.
- **Off:** if the pool has no reservation left, **a VM that needs one can't power on**.

VMs can always use more than the pool's reservation if the host has it free. **To cap a pool, set a limit.**

Source: [Managing resource pools](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-resource-management/managing-resource-pools.html).

```powershell
# PowerCLI — create a resource pool
New-ResourcePool -Name "GOLD" `
  -Location (Get-Cluster "PROD-CLUSTER") `
  -CpuSharesLevel High `
  -CpuReservationMhz 40000 `
  -MemSharesLevel High `
  -MemReservationGB 200 `
  -MemExpandableReservation $false

# Move a VM into a resource pool
Move-VM -VM "DB-PROD01" -Destination (Get-ResourcePool "GOLD")
```

### Keep Pools Simple

Nesting resource pools more than two levels deep creates unpredictable scheduling behaviour and makes capacity planning nearly impossible. Flat or two-level hierarchies (cluster → pool → VMs) are the operational standard.

---

## NUMA Topology and vNUMA

In a server with several CPU sockets, each socket has its own memory. A socket and its memory are a **NUMA node**. A CPU core reaches its own node's memory faster than another node's memory.

| Example host: 2 nodes, each with 24 cores and 384 GB | Fits in one node? |
|---|---|
| VM with 16 vCPUs and 256 GB | **Yes.** All its memory can be local |
| VM with 32 vCPUs and 256 GB | No. It has more vCPUs than one node has cores |
| VM with 16 vCPUs and 512 GB | No. It has more memory than one node |

Some CPUs can be set in the BIOS to show **more than one node per socket**. Check the real number of nodes on your host.

### How vSphere Handles NUMA

ESXi's NUMA scheduler attempts to fit each VM entirely within a single NUMA node. If the VM is too large, it splits the VM across nodes and uses **vNUMA** to expose virtual NUMA topology to the guest OS.

vNUMA turns on by itself for VMs with **more than 8 vCPUs**. The guest can then keep each program close to its memory.

- **Leave the topology on automatic** unless the application maker tells you to change it.
- **CPU Hot Add normally turns vNUMA off.** Leave it off for large VMs.
- In vSphere 8, VMs with hardware version 20 get a better automatic topology.

```bash
# Number of NUMA nodes and total memory on this host
esxcli hardware memory get
```

```text title="What to look for"
"NUMA Node Count". Divide the host's cores and memory by it to get the size of one node.
```

Source: [Performance Best Practices for vSphere 8.0 Update 3](https://www.vmware.com/docs/vsphere-esxi-vcenter-server-80U3-performance-best-practices).

### NUMA-Aware VM Sizing Guidelines

| Guideline | Reason |
|---|---|
| Size VMs to fit within one NUMA node | Eliminates remote memory access penalty |
| Don't give a VM more vCPUs than it uses | A 48-vCPU VM on a 2×24-core host always spans both nodes |
| Keep CPU Hot Add off for VMs with more than 8 vCPUs | It turns vNUMA off |
| Don't pin VMs with `numa.nodeAffinity` | It stops ESXi from balancing the nodes |
| Monitor NUMA migrations in esxtop | Column `N%L` shows % of memory accesses that are local |

To check a running VM, run `esxtop`, press `m`, then `f`, and turn on the NUMA fields. `N%L` is the share of the VM's memory that's local. **Look into it if it stays below 80%.**

---

## DRS and Resource Management Integration

DRS (Distributed Resource Scheduler) uses the share/reservation/limit values to make migration decisions. Key interactions:

- DRS checks the cluster **every minute** and gives each VM a **DRS score**. It moves a VM if another host would run it better, after counting the cost of the move
- Shares, reservations and limits decide how much each VM is entitled to when resources are short
- A VM can only move to a host that has enough unreserved capacity for its reservation
- The **automation level** decides whether DRS moves VMs itself or only suggests it

```powershell
# See the current suggestions
Get-DrsRecommendation -Cluster "PROD-CLUSTER" -Refresh | Format-List

# Apply only the most important ones. This moves VMs
Get-DrsRecommendation -Cluster "PROD-CLUSTER" -Priority 1,2 |
  Invoke-DrsRecommendation -Confirm
```

If DRS is fully automated, this list is normally empty because the moves are already done.

### DRS Threshold (Migration Aggressiveness)

| Level | What DRS does |
|---|---|
| 1 (Conservative) | Only moves it **must** make, for rules or maintenance mode. **It doesn't balance load** |
| 2 | Moves VMs only when the cluster is at or near its limit |
| 3 (Default) | Suits mostly stable workloads |
| 4 | Suits workloads with sudden peaks |
| 5 (Aggressive) | Suits workloads that change all the time. Makes the most moves |

Source: [Performance Best Practices for vSphere 8.0 Update 3](https://www.vmware.com/docs/vsphere-esxi-vcenter-server-80U3-performance-best-practices).

---

## Memory Counters Reference

| Counter | Meaning | Threshold to watch |
|---|---|---|
| `mem.active.average` | Memory actively used by guest (working set) | — |
| `mem.consumed.average` | Host memory the VM is using, without its overhead | — |
| `mem.overhead.average` | ESXi overhead for this VM | — |
| `mem.vmmemctl.average` | Balloon driver inflation (guest-reclaimed pages) | > 0 indicates host pressure |
| `mem.swapped.average` | Memory in host swap now | > 0 means the host was short of memory at some point |
| `mem.compressed.average` | Pages in ESXi compression cache | > 0 indicates host pressure |
| `mem.swapinRate.average` | Speed of reading swapped memory back from disk | > 0 means the VM is slowed down now |

---

## Operational Checklist — Resource Management Health

1. **CPU wait:** in `esxtop`, press `c`. Look for `%RDY` above 5% for each vCPU.
2. **CPU limits:** in the same view, look for `%MLMTD` above 0.
3. **Memory shortage:** press `m`. Look for `MCTLSZ` or `SWR/s` above 0.
4. **NUMA:** in the memory view, look for `N%L` below 80%.
5. **Pools and VMs:** run the commands below.

```powershell
# Pool settings, with the number of VMs in each pool
Get-ResourcePool | Select-Object Name, CpuSharesLevel, CpuReservationMHz, CpuLimitMHz,
  MemReservationGB, MemLimitGB, @{N='VMs';E={ ($_ | Get-VM).Count }}

# VMs with a CPU or memory limit. -1 means no limit
Get-VM | Get-VMResourceConfiguration |
  Where-Object { $_.CpuLimitMhz -ne -1 -or $_.MemLimitGB -ne -1 } |
  Select-Object VM, CpuLimitMhz, MemLimitGB
```

**Most VMs don't need a reservation.** Use one for VMs that must stay fast when the host is short of memory, or when the software maker asks for it.

---

## Quick Reference — Key Values

| Parameter | Default / Threshold | Notes |
|---|---|---|
| CPU Ready to look into | 5% for each vCPU | Above 10%, users usually notice |
| Memory balloon counter | `mem.vmmemctl` > 0 | The host is short of memory, or a limit is set |
| Memory swap counter | `mem.swapinRate` > 0 | The VM is being slowed down now |
| Share levels (CPU) | Low 500 / Normal 1000 / High 2000 per vCPU | Relative, not absolute MHz |
| Host swap file location | Same datastore as VM | Size = configured RAM minus reservation |
| vNUMA auto-enable threshold | VMs with > 8 vCPUs | Exposes virtual NUMA to guest OS |
| DRS threshold | Level 3 | Level 1 doesn't balance load |
| Expandable reservation default | Enabled | Pools can borrow from parent |

---

## Related Pages

- [Cluster Services — DRS, HA, and vSAN](../cluster-services/)
- [vSphere Monitoring](../vsphere-monitoring/)
- [vSphere Storage Concepts](../vsphere-storage/)
