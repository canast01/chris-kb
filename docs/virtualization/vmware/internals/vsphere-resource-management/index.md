---
tags:
  - internals
  - vmware
search:
  boost: 1.5
description: "How vSphere shares CPU and memory between machines: reservations, limits, shares, resource pools, NUMA and DRS levels."
---
# vSphere Resource Management

<div class="kb-summary">
How vSphere shares CPU and memory, which settings help, and which ones do harm.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "Is the host full?" {shape: diamond}
n: "Everyone gets\nwhat they ask for"
r: "First:\nthe reservations"
s: "Then: the rest,\nby shares"
l: "A limit counts\nalways, even when\nthe host is empty"
q -> n: "no"
q -> r: "yes"
r -> s
n -> l
s -> l
```

## In Short

- **Most machines need no settings.** Leave them on the defaults
- **Avoid limits.** They slow a machine down even on an empty host
- **Don't use resource pools as folders.** It makes sharing unfair
- **Give a machine only the CPUs it uses.** More can make it slower

## The Three Settings

| Setting | Meaning | Default |
|---|---|---|
| **Reservation** | This much is always guaranteed | 0 |
| **Limit** | Never more than this | Unlimited |
| **Shares** | Who gets more when there isn't enough | Normal |

| Shares | For each virtual CPU | For each MB of memory |
|---|---|---|
| Low | 500 | 5 |
| Normal | 1,000 | 10 |
| High | 2,000 | 20 |

**Example:** 4 CPUs with *High* are 8,000 shares. 2 CPUs with *Normal* are 2,000. On a full host, the first machine can get 4 times as much.

**Use a reservation** only for machines that must stay fast, or if the software maker asks for it. A machine can only start on, or move to, a host with that much left. Memory that a machine has used from its reservation stays with it. CPU is given back when it's idle.

??? info "PowerCLI: see and change the settings"

    ```powershell
    # Every machine with a limit. -1 means no limit
    Get-VM | Get-VMResourceConfiguration |
      Where-Object { $_.CpuLimitMhz -ne -1 -or $_.MemLimitGB -ne -1 } |
      Select-Object VM, CpuLimitMhz, MemLimitGB
    # One machine: look first, then set. -WhatIf only shows what would happen
    Get-VM "DB-PROD01" | Get-VMResourceConfiguration
    Get-VM "DB-PROD01" | Get-VMResourceConfiguration |
      Set-VMResourceConfiguration -CpuReservationMhz 2000 -WhatIf
    ```

## When the CPU Is Short

Look at **CPU Ready** for each virtual CPU: below 5% is normal, above 10% users notice it. How to read and convert it: [Monitoring](../vsphere-monitoring/index.md#cpu-ready-in-vcenter).

- **Limit set?** `%MLMTD` in esxtop is above 0. The waiting for a limit also counts as Ready time
- **Too many virtual CPUs?** All CPUs of a machine must run at about the same pace. If not, ESXi stops some of them (`%CSTP`)

## When the Memory Is Short

| State of the host | What ESXi does |
|---|---|
| High | Nothing |
| Clear | Splits large pages, to share the same ones |
| Soft | **Balloon:** asks the guest to give memory back |
| Hard | **Compresses and swaps.** Machines get slow |
| Low | The same, and can stop machines that want more |

To see it: `esxtop`, key `m`, top lines ([KB 374743](https://knowledge.broadcom.com/external/article/374743)).

- **No VMware Tools means no balloon.** Then ESXi must swap, and that's much worse
- **Balloon above 0?** The host is short of memory, or the machine or its pool has a limit
- **The swap file** is as large as the memory minus the reservation. Plan the space
- **Page sharing between machines** is off for security. Leave it off ([KB 323624](https://knowledge.broadcom.com/external/article/323624))
- Each machine also needs a little memory for itself. Plan that too, and keep room for **one failed host**

??? info "The counters in vCenter"

    | Counter | Meaning | Look closer |
    |---|---|---|
    | `mem.active.average` | Used a short time ago. An estimate | |
    | `mem.consumed.average` | Memory of the host that it uses | |
    | `mem.overhead.average` | What ESXi needs for this machine | |
    | `mem.vmmemctl.average` | Balloon | Above 0 |
    | `mem.compressed.average` | Compressed | Above 0 |
    | `mem.swapped.average` | In swap. Can be old | Above 0 |
    | `mem.swapinRate.average` | Read from swap **now** | Above 0: it's slow now |

## Resource Pools

A pool is a group of machines that shares a reservation, a limit and **one** set of shares.

!!! warning "The common trap"
    Pool GOLD has *High* shares and 50 machines. Pool DEV has *Low* shares and 2. GOLD gets 4 times as much, but divides it by 25 times as many. **Each GOLD machine gets less than each DEV machine.**

- To sort machines, use **folders or tags**
- Don't put machines next to pools. They compete with a whole pool
- Two levels are enough
- Turn on **Scale Descendant's Shares** (since 7.0), so that the number of machines counts

**Expandable reservation** (on by default): a pool can borrow from above when its own reservation is used up. If it's off, a machine that needs a reservation **can't start**. It has nothing to do with a limit.

Source: [Resource pools](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-resource-management/managing-resource-pools.html).

??? info "PowerCLI: see and create pools"

    ```powershell
    Get-ResourcePool | Select-Object Name, CpuSharesLevel, CpuReservationMHz, CpuLimitMHz,
      MemReservationGB, MemLimitGB, @{N='VMs';E={ ($_ | Get-VM).Count }}

    New-ResourcePool -Name "GOLD" -Location (Get-Cluster "PROD-CLUSTER") `
      -CpuSharesLevel High -CpuReservationMhz 40000 -MemSharesLevel High -MemReservationGB 200
    Move-VM -VM "DB-PROD01" -Destination (Get-ResourcePool "GOLD")
    ```

## Large Machines: NUMA

Each processor has its own memory. Memory of the other processor is slower. So a machine should **fit into one processor and its memory**.

**Example:** a host with 2 processors, each 24 cores and 384 GB:

| Machine | Fits? |
|---|---|
| 16 CPUs, 256 GB | **Yes** |
| 32 CPUs, 256 GB | No, too many CPUs |
| 16 CPUs, 512 GB | No, too much memory |

- Find the size: `esxcli hardware memory get` shows *NUMA Node Count*. Divide the cores and the memory by it
- With **more than 8 virtual CPUs**, the guest sees the NUMA layout by itself. Leave it on automatic
- **CPU Hot Add turns this off.** Keep it off for large machines
- Don't tie machines to a node with `numa.nodeAffinity`
- Check it: `esxtop`, key `m`, field `N%L`. Look closer below 80%

Source: [VMware best practices](https://www.vmware.com/docs/vsphere-esxi-vcenter-server-80U3-performance-best-practices).

## DRS Levels

DRS looks at the cluster **every minute**, and moves a machine if it runs better elsewhere.

| Level | What it does |
|---|---|
| 1 | Only what it **must**: rules and maintenance. **No balancing** |
| 2 | Only when the cluster is almost full |
| **3** | Default. Good for most |
| 4 | For loads with sudden peaks |
| 5 | Moves the most |

More: [Cluster Services](../cluster-services/index.md#drs-balances-the-load).

## Monthly Check

- [ ] No forgotten limits (command above)
- [ ] CPU Ready below 5% for each CPU
- [ ] `MCTLSZ` and `SWR/s` are 0
- [ ] `N%L` is above 80%
- [ ] The cluster still has room for one failed host

## See also

- [vSphere Monitoring](../vsphere-monitoring/index.md)
- [Cluster Services](../cluster-services/index.md)
- [vSphere Storage](../vsphere-storage/index.md)
