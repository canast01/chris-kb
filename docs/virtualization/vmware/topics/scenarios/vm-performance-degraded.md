---
tags:
  - scenarios
  - vmware
description: "A VM is slow: work from the complaint to the cause with a few numbers, before you change anything."
---
# VM Performance Degraded

<div class="kb-summary">
Users say that a VM is slow. Find out which part is slow, before you change anything.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

**Slow** can mean the application, the guest, the host, the storage or the network. Measure first. A change without a number makes it harder to find the cause.

```d2
direction: down

a: "Users say: it is slow"
b: "One VM or many?" {shape: diamond}
m: "What do they share?\nHost, datastore, network"
c: "Which number is high?" {shape: diamond}
cpu: "CPU ready"
mem: "Swap or balloon"
dsk: "Disk latency"
net: "Dropped packets"
app: "None: look inside\nthe guest"

a -> b
b -> m: many
b -> c: one
m -> c
c -> cpu
c -> mem
c -> dsk
c -> net
c -> app
```

## Step 1: Ask

- What exactly is slow, and for whom?
- Since when? All the time, or at certain hours?
- What changed: a patch, a backup, a new VM, a storage policy?

## Step 2: One VM or many?

| Slow | Look at first |
|---|---|
| One VM | The VM and its guest |
| All VMs on one host | The host: processor, memory, network cards |
| All VMs on one datastore | The storage |
| Everything | Storage network, array, vSAN resync |

Also check for work in progress: **backups, snapshots, vMotion, a vSAN resync**.

## Step 3: Measure

SSH to the host of the VM, and start `esxtop`. Compare with a normal day in **VM → Monitor → Performance → Advanced**.

| Key | Column | Look closer when | Go to |
|---|---|---|---|
| `c` | `%RDY` for each vCPU | above 5% ([KB 304594](https://knowledge.broadcom.com/external/article/304594)) | [CPU](../../operations/troubleshooting/vm-performance-issue.md#the-vm-is-slow-cpu) |
| `m` | `SWR/s`, `SWW/s`, `MCTLSZ` | above 0, and it stays | [CPU and memory contention](vm-cpu-memory-contention.md) |
| `u` | `DAVG/cmd`, `KAVG/cmd` | much higher than normal | [The datastore is slow](../../operations/troubleshooting/datastore-inaccessible.md#the-datastore-is-slow) |
| `n` | `%DRPTX`, `%DRPRX` | above 0, and it stays | [Network](../../operations/troubleshooting/network-connectivity-issue.md) |

`%RDY` is the **sum** of all vCPUs, so divide by their number ([KB 387750](https://knowledge.broadcom.com/external/article/387750)).

**Save the numbers** before you change anything. This records 5 minutes:

```bash
esxtop -b -d 10 -n 30 > /vmfs/volumes/<datastore>/esxtop-<vm>.csv
```

## Step 4: On vSAN

```bash
esxcli vsan debug resync summary get
esxcli vsan debug object health summary get
```

A resync takes disk time from the VMs. Usually, wait for it. If VMs suffer a lot, you can slow the resync down in vSAN, but then the data has fewer copies for longer. Ask support first.

For history, use **VM → Monitor → vSAN → Performance**.

## Step 5: Fix one thing

| Cause | Fix |
|---|---|
| Host is too busy | Move the VM, or let DRS do it |
| CPU or memory **limit** on the VM or its resource pool | Remove it, if nobody needs it |
| Too many vCPUs (`%CSTP` is high) | Reduce them in a maintenance window |
| Old, large snapshots | [Snapshot Cleanup](../../operations/runbooks/snapshot-cleanup.md) |
| Slow storage | Storage team, with your numbers |
| Busy process in the guest | Owner of the application |

Change **one** thing, measure again, and write it down. **Don't switch off the firewall or remove its rules as a test.** If you suspect NSX, trace the traffic: [NSX connectivity](nsx-connectivity-broken.md).

## Verify

- [ ] The users say that it's fast again
- [ ] The number that was high is normal, also at the busy time of day
- [ ] The cause and the fix are written down

## See also

- [VM Performance](../../operations/troubleshooting/vm-performance-issue.md), with the details for each number
- [VM performance checks](../../reference/quick-reference/vm-performance-checks.md)
- [Decision tree: slow VM](../../reference/quick-reference/decision-tree-vm-slow.md)
- [Scenarios](index.md)
