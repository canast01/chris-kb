---
tags:
  - internals
  - vmware
---
# vSphere Cluster Services — DRS, HA, FT, and vCLS

vSphere cluster services are the group of features that collectively make a cluster of ESXi hosts behave as a resilient, self-managing compute platform. vSphere High Availability (HA), Distributed Resource Scheduler (DRS), Fault Tolerance (FT), and vSphere Cluster Services (vCLS) are complementary — each addresses a different failure scenario or resource management goal. Understanding how they interact is essential for both day-to-day administration and for the VCP-DCV 8 exam.

---

## Overview — How the Services Relate

| Feature | What it solves | Recovery time | Workload impact |
|---|---|---|---|
| HA | Host or VM failure | Minutes (VM restart) | Brief outage |
| DRS | Resource imbalance | None (live vMotion) | Zero (fully automated) |
| FT | Continuous availability | Zero (instant failover) | Small overhead always |
| vCLS | Keeps DRS working in vSphere 7 and 8 | N/A | Minimal (small system VMs) |

> **VCP-DCV Exam Note:** HA and DRS are cluster-level settings configured on the cluster object in vCenter. FT is configured per VM. vCLS is on by default from vSphere 7.0 Update 1. An administrator can remove its VMs with retreat mode.

---

## vSphere HA

vSphere HA monitors ESXi hosts and VMs in a cluster and automatically restarts VMs on surviving hosts when a host fails. It is the foundational resilience feature for any vSphere cluster.

### Failure Detection — Heartbeats

HA uses two heartbeat mechanisms to determine whether a host has failed:

**Network heartbeats:** the primary host and the secondary hosts contact each other every second over the management network.

**Datastore heartbeats:** if the network heartbeats stop, the primary host also checks shared datastores. That shows whether the host has really failed or has only lost its network. HA picks two datastores by default.

| What the primary host sees | What it means |
|---|---|
| No network heartbeats, no ping reply, no datastore heartbeats | The host has **failed**. Its VMs restart on other hosts |
| No network heartbeats, but datastore heartbeats continue | The host is **isolated** or **partitioned**. It's still running |

**How long it takes:** by default, a host counts as failed after about 15 seconds without heartbeats or a ping reply. The VMs then still have to start, so expect an outage of a few minutes. See [Failure Detection and Host Network Isolation](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere-sdks-tools/8-0/web-services-sdk-programming-guide/resource-management/managing-ha-clusters/failure-detection-and-host-network-isolation.html).

### Admission Control

Admission control reserves cluster capacity to guarantee that HA can restart VMs after a host failure. vCenter will block VM power-ons that would exceed reserved capacity.

**Policy options:**

| Policy | How it works | Best for |
|---|---|---|
| Cluster resource percentage | Reserves a share of the total CPU and memory | Most clusters |
| Slot policy | Reserves enough slots to cover the failure of N hosts | Clusters where VMs have similar reservations |
| Dedicated failover hosts | Named hosts held in reserve, not used for VMs | Regulatory requirements |

**Slot-based calculation:**

A slot is big enough for any powered-on VM in the cluster:
- Slot CPU = highest VM CPU reservation (32 MHz if a VM has none)
- Slot Memory = highest VM memory reservation + memory overhead

Total slots = sum of slots available on all hosts. HA admission control uses this to enforce a minimum number of free slots.

> **VCP-DCV Exam Note:** The slot size is set by the LARGEST reservation across all VMs in the cluster. A single VM with a large reservation inflates the slot size and reduces available slots for all others. You can cap the slot size via an advanced HA setting (`das.slotCpuInMHz`, `das.slotMemInMB`).

### Restart Priority and VM Monitoring

**Restart priority** controls which VMs HA restarts first when host capacity is limited:

- Highest → High → Medium → Low → Disabled
- Disabled means HA will NOT restart that VM

**VM Monitoring** — HA can also restart individual VMs that have crashed (without the host failing):
- Monitors VMware Tools heartbeats from within the guest
- If heartbeats stop for a configurable period → VM restart
- **VM and Application Monitoring** — goes further; custom heartbeats from inside the application

### Network Partitions and Isolation Response

**Partition** — the cluster splits into two groups that cannot communicate with each other. Each partition elects its own primary host, which looks after the VMs in that partition. This is not a failure state — it is a degraded state.

**Isolation** — a host is still running, but it can't reach any other host or its isolation addresses over the management network.

**Isolation response** options:

| Setting | Behavior |
|---|---|
| Power off and restart VMs | VMs powered off immediately; HA restarts them on other hosts |
| Shut down and restart VMs | Clean guest OS shutdown; takes longer |
| Disabled (leave powered on) | VMs keep running on the isolated host |

> **VCP-DCV Exam Note:** By default, the isolated host leaves its VMs running. If that host also loses its storage, two copies of a VM can end up running (split-brain), although only one can write to the disks. VM Component Protection helps prevent that. See [Determining Responses to Host Issues](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/how-vsphere-ha-works/determining-responses-to-host-issues.html).

---

## vSphere DRS

DRS balances CPU and memory load across the hosts in a cluster by live-migrating (vMotion) VMs to less-loaded hosts. Since vSphere 7, DRS runs every minute and checks how well each VM runs on its host. It moves a VM, or suggests a move, when the benefit is big enough for the migration threshold.

### Automation Levels

| Level | What happens | Admin action required |
|---|---|---|
| Manual | DRS generates recommendations only | Admin must apply each recommendation |
| Partially Automated | DRS automatically places VMs at power-on; recommendations for running VMs | Admin applies running-VM recommendations |
| Fully Automated | DRS automatically places and migrates VMs | None |

> **VCP-DCV Exam Note:** "Partially Automated" only auto-places VMs at initial power-on. Once running, it still requires manual approval for migrations. Fully Automated is the recommended setting for most production clusters.

### DRS Score and Migration Threshold

**DRS Score** (vSphere 7.0+) — each VM is assigned a score from 1-100 representing how well its resource needs are being met on its current host. A score of 100 means ideal placement.

- Cluster DRS score = average of all VM DRS scores
- DRS tries to maximise the cluster score with each migration decision

**Migration threshold** — a slider from 1 (Conservative) to 5 (Aggressive):
- Conservative → DRS only makes moves that must happen, such as following rules or emptying a host for maintenance
- Aggressive → DRS moves VMs for smaller improvements

```d2
direction: down

a: "DRS runs\nevery minute, vSphere 7 and later" {shape: rectangle}
q: "Is a move worth it\nat this threshold?" {shape: diamond}
n: "Leave the VM where it is" {shape: rectangle}
m: "Automation level?" {shape: diamond}
v: "Move the VM with vMotion" {shape: rectangle}
r: "Show a recommendation\nan admin applies it" {shape: rectangle}

a -> q
q -> n: "No"
q -> m: "Yes"
m -> v: "fully automated"
m -> r: "manual or partial"
```

### Affinity and Anti-Affinity Rules

**VM-VM rules** — define whether two VMs should run on the same host or different hosts:
- "Keep together" (affinity) — useful for latency-sensitive VM pairs
- "Separate" (anti-affinity) — used for HA pairs (e.g., two domain controllers should never be on the same host)

**VM-Host rules** — define which hosts a group of VMs can run on:
- "Must run on" — hard rule; DRS enforces it and HA respects it
- "Should run on" — soft rule; DRS tries to comply but HA can override on failover

> **VCP-DCV Exam Note:** Hard rules ("Must") are enforced even at the cost of leaving a VM powered off if no compliant host is available. Soft rules ("Should") are a preference — HA can violate them to restart a VM. Prefer soft rules unless there is a strict licensing or security requirement.

### Resource Pool Hierarchy

Resource pools allow you to partition cluster resources and apply them to groups of VMs. They sit in a tree below the cluster root resource pool.

```text
Cluster Root Pool
├── Production Pool  (High shares, 16 GHz reservation)
│   ├── Web VMs
│   └── DB VMs
├── Dev Pool         (Normal shares, no reservation)
│   └── Dev VMs
└── DMZ Pool         (Low shares, 100 MHz limit)
    └── Bastion VMs
```

**Resource pool attributes:**

| Attribute | Purpose |
|---|---|
| Shares | Relative priority when there is contention; Low/Normal/High or custom |
| Reservation | Guaranteed minimum CPU/memory; carved from parent pool |
| Limit | Hard cap; VM cannot use more even if resources are idle |
| Expandable reservation | Whether child pools can draw from parent's unreserved capacity |

> **VCP-DCV Exam Note:** Limits are dangerous on VMs because they prevent the VM from using idle host resources. Use limits on resource pools, not individual VMs, unless you have a specific reason. Reservations on child pools reduce the parent pool's available capacity even when not used.

### Proactive HA

Proactive HA integrates with hardware monitoring (via vSphere APIs for Health / IPMI) to detect degraded hardware (failed PSU, failing disk controller) before the host goes down. When degradation is detected, DRS evacuates VMs from that host before the failure occurs.

Requires:
- A monitoring solution that exposes hardware state via vCenter (e.g., Dell OMIVV, HP OneView)
- DRS Fully Automated or admin approval

---

## Fault Tolerance (FT)

FT provides zero-downtime protection for individual VMs by running a live shadow copy (secondary VM) on a separate host. If the primary host fails, the secondary takes over instantly with no VM restart.

### How FT Works

Since vSphere 6.0, FT uses **Fast Checkpointing**. The older vLockstep method, which replayed every CPU event, is gone.

1. The primary VM does the work.
2. Its changes are sent to the secondary VM on another host many times a second, over the FT logging network.
3. Each VM has its own copy of the disks. Disk writes go to both.
4. If the primary's host fails, the secondary takes over at once, with the same network identity.
5. FT then creates a new secondary on another host.

**FT doesn't protect against problems inside the VM.** A crash, a bad update or a deleted file affects both copies.

Sources: [How Fault Tolerance Works](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/providing-fault-tolerance-for-virtual-machines/how-fault-tolerance-works.html) and [VMware's FT architecture paper](https://www.vmware.com/docs/vmware-vsphere6-ft-arch-perf).

### FT Requirements and Limitations

| Requirement | Detail |
|---|---|
| Maximum vCPUs | 8 per VM with Enterprise Plus, 2 with Standard ([vSphere 7 licensing](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-availability/providing-fault-tolerance-for-virtual-machines/fault-tolerance-requirements-limits-and-licensing.html)) |
| Default limits per host | 4 FT VMs and 8 FT vCPUs. You can raise both |
| Maximum memory | 128 GB per FT-protected VM |
| Snapshots | Not supported, except the disk-only snapshots that backup software takes |
| Storage vMotion | Not supported. Turn FT off first |
| Memory reservation | Set to the VM's full memory size |
| Dedicated NIC | A dedicated 10 Gb NIC for FT logging traffic is strongly recommended |
| Storage | VM must not use physical RDMs |
| vSphere replication | Cannot be used alongside FT |
| vSAN | Supported |

> **VCP-DCV Exam Note:** FT does not support snapshots. If you need a snapshot, you must first disable FT, take the snapshot, then re-enable FT. This is a common exam distractor — Backup software that uses disk-only snapshots (VADP) still works. See [unsupported features](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/providing-fault-tolerance-for-virtual-machines/fault-tolerance-interoperability/vsphere-features-not-supported-with-fault-tolerance.html).

### FT vs HA — When to Use Each

| Scenario | Use HA | Use FT |
|---|---|---|
| Most production VMs | Yes | No (too much overhead) |
| Stateful transaction processing (payments, PBX) | No | Yes |
| Small, well-defined critical VM (up to 8 vCPU) | No | Yes |
| Large VM (more than 8 vCPU or 128 GB RAM) | Yes | Cannot use FT |
| VMs requiring snapshots | Yes | No |
| Application-level clustering (Oracle RAC, WSFC) | Yes | Not needed |

---

## vSphere Cluster Services (vCLS)

vCLS was introduced in vSphere 7.0 Update 1 as a first step towards running cluster services without depending on vCenter. It runs small agent VMs inside the cluster. **DRS still needs vCenter**: while vCenter is offline, DRS doesn't balance the cluster. HA still restarts VMs after a host failure, because the HA agents on the hosts do that work, but you need vCenter to configure HA. See [vSphere Cluster Services](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-and-host-management/vsphere-concepts-and-features-host-management/vsphere-cluster-services-vcls-host-management.html).

### Agent VMs

vCLS automatically deploys up to three small agent VMs per cluster (one per host, up to three). These VMs:
- Run on the cluster's datastores (selected automatically or configured manually)
- Keep cluster services healthy; in vSphere 7 and 8, DRS doesn't run without them
- Cannot be managed like normal VMs (they are system VMs)
- Consume minimal resources (~1 vCPU, 128 MB RAM each)

```text
vCenter Server
         │
         │  Runs DRS, deploys the vCLS VMs
         ▼
  ┌───────────────────────────────────────────────────────────────────────────────────────────────────────┐
  │           vSphere Cluster            │
  │                                      │
  │  ┌──────────┐ ┌──────────┐ ┌──────┐  │
  │  │ Host A   │ │ Host B   │ │ HostC│  │
  │  │          │ │          │ │      │  │
  │  │ [vCLS-1] │ │ [vCLS-2] │ │      │  │
  │  └──────────┘ └──────────┘ └──────┘  │
  │                                      │
  │  vCLS VMs keep cluster services      │
  │  healthy. DRS still needs vCenter.   │
  └───────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

### Retreat Mode

An administrator turns on **retreat mode** to remove the vCLS VMs from a cluster, for example before datastore maintenance. In vSphere 7 and 8, while retreat mode is on:

- DRS stops working on that cluster, so VMs don't move off a host by themselves when you put it in maintenance mode
- HA **Optimal Placement** (the enhanced placement logic that uses DRS) is disabled
- Basic HA restart functionality continues to work
- In vSphere 9.0 and later, DRS and HA no longer need vCLS, so retreat mode doesn't affect them. See [Broadcom KB 316514](https://knowledge.broadcom.com/external/article/316514/disable-vcls-on-a-cluster-via-retreat-mo.html)

> **VCP-DCV Exam Note:** Retreat mode does NOT mean HA stops working. VMs still restart after host failures. What stops is DRS-driven optimisation and HA's use of DRS for initial placement (called "HA Optimal Placement"). The cluster degrades gracefully, it does not fail.

### Managing vCLS Agent VMs

You cannot delete vCLS VMs through normal vCenter UI actions — they are automatically re-created. To relocate them (e.g., to a specific datastore):

```text
vSphere Client:
  Cluster → Configure → vSphere Cluster Services → Datastores
  → Select allowed datastores for vCLS VMs
```

To remove the vCLS VMs from a cluster, use retreat mode. Follow the steps for your version in [Broadcom KB 316514](https://knowledge.broadcom.com/external/article/316514/disable-vcls-on-a-cluster-via-retreat-mo.html).

> **VCP-DCV Exam Note:** Know that vCLS VMs are managed by the system, that they are created again if you delete them, and that DRS in vSphere 7 and 8 depends on them.

---

## Resource Pools — Detailed Reference

### Shares Explained

Shares only matter during contention. When the cluster has idle resources, all VMs get what they need regardless of shares. When resources are scarce:

```text
Pool A: High shares (4000)   → gets 4000/(4000+2000+1000) = 57% of contested resources
Pool B: Normal shares (2000) → gets 2000/7000 = 29%
Pool C: Low shares (1000)    → gets 1000/7000 = 14%
```

### Sample Resource Pool Configuration

```text
Cluster: PROD-CLUSTER-01
  Resource Pool: PROD-CRITICAL
    Shares: High
    CPU Reservation: 20 GHz
    CPU Limit: Unlimited
    Mem Reservation: 64 GB
    Mem Limit: Unlimited
    Expandable: No
    ├── VM: DB-01 (8 vCPU, 32 GB)
    └── VM: APP-01 (4 vCPU, 16 GB)

  Resource Pool: PROD-STANDARD
    Shares: Normal
    CPU Reservation: 0
    CPU Limit: Unlimited
    Mem Reservation: 0
    Mem Limit: Unlimited
    Expandable: Yes
    └── VM: WEB-01 (2 vCPU, 4 GB)

  Resource Pool: DEV
    Shares: Low
    CPU Reservation: 0
    CPU Limit: 8 GHz
    Mem Reservation: 0
    Mem Limit: 32 GB
    Expandable: Yes
    └── VM: DEV-01 (4 vCPU, 8 GB)
```

> **VCP-DCV Exam Note:** An Expandable Reservation on a child pool means it can borrow from its parent pool's unreserved capacity when its own reservation is exhausted. Setting Expandable to "No" strictly caps the child pool at its own reservation. The root resource pool's reservation is the total cluster capacity.

### Over-Commitment Risks

Over-committing CPU is usually acceptable (VMs rarely use 100% simultaneously). Over-committing **memory** is riskier because:
- ESXi must use balloon driver, swap, or transparent page sharing (TPS) to reclaim memory
- Ballooning causes guest OS pressure and can trigger swap-to-disk in the guest
- Swap-to-disk in the hypervisor (host-level swap) causes severe I/O latency

Always monitor the cluster memory utilization metric `mem.usage.average` and the balloon/swap counters in vCenter performance charts.

---

## HA vs DRS vs FT — Use Case Comparison

| Scenario | HA | DRS | FT |
|---|---|---|---|
| Host loses power unexpectedly | Restarts VMs on surviving hosts | Cannot prevent failure | Secondary takes over instantly |
| Cluster is imbalanced (one host at 90% CPU) | No action | Migrates VMs to less-loaded host | No action |
| VM OS crashes or hangs | VM Monitoring restarts VM | No action | No action (secondary also in same state) |
| Host hardware degrades (PSU failure) | Reacts after failure | Proactive HA evacuates before failure | Secondary takes over if primary fails |
| Need zero RPO and zero RTO | Not sufficient | Not applicable | Yes, this is FT's purpose |
| Application uses multiple large VMs | Yes | Yes | Cannot (max 8 vCPU per FT VM) |
| vCenter goes offline | Still restarts VMs; you can't change its settings | Stops until vCenter is back | Continues independently |

---

## Quick Reference — Key Settings and Defaults

| Setting | Default | Location |
|---|---|---|
| HA heartbeat interval | 1 second | Fixed |
| Time until HA treats a host as failed | About 15 seconds | Built in |
| DRS run interval | 1 minute (vSphere 7.0 and later) | Fixed |
| DRS migration threshold | 3 (middle) | Cluster DRS settings |
| FT max vCPU | 8 (Enterprise Plus) | Depends on the license |
| FT max RAM | 128 GB | Fixed (product limit) |
| vCLS agent VMs per cluster | Up to 3 | Automatic |
| HA isolation response default | Disabled (VMs stay powered on) | Cluster HA settings |
| Admission control default | Cluster resource percentage, 1 host failure | Cluster HA settings |
