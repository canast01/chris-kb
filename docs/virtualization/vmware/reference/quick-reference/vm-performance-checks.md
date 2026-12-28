---
tags:
  - reference
  - vmware
description: "The esxtop and vCenter numbers to check when a VM is slow, and what they mean."
---
# VM Performance Checks

<div class="kb-summary">
The numbers to check when a VM is slow, and what each one means.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "esxtop, while\nthe VM is slow"
c: "c: processor"
m: "m: memory"
d: "u: disk"
n: "n: network"

a -> c
a -> m
a -> d
a -> n
```

## Before you measure

- Ask what is slow, since when, and at which times
- Ask what changed: a patch, a move, a backup, a snapshot
- Find the host of the VM. Start `esxtop` there **while it is slow**

## The numbers

| Key | Column | Look closer when | It means |
|---|---|---|---|
| `c` | `%RDY` | Above 5% for each virtual processor ([KB 304594](https://knowledge.broadcom.com/external/article/304594)) | The VM waits for a processor |
| `c` | `%CSTP` | It stays above a few percent | The VM has too many virtual processors |
| `c` | `%MLMTD` | Above 0 | A CPU limit slows the VM. Remove it |
| `m` | `MCTLSZ` | Above 0, and it stays | The host takes memory back |
| `m` | `SWR/s`, `SWW/s` | Above 0 | The host swaps. Act now |
| `u` | `DAVG/cmd` | Much higher than normal | The storage is slow |
| `u` | `KAVG/cmd` | Clearly above 0 | The host's own queue is full |
| `n` | `%DRPTX`, `%DRPRX` | Above 0 | Packets are dropped |

`%RDY` is the **sum** of all virtual processors, so divide it by their number ([KB 387750](https://knowledge.broadcom.com/external/article/387750)).

In vCenter, the same values are in **VM → Monitor → Performance → Advanced**. They show the past too. There, CPU ready is in milliseconds.

## All numbers are good?

Then look **inside the guest**: processor, memory, full disks, antivirus, updates and the app itself. Many slow VMs aren't a VMware problem.

## Fix it

| Problem | First try |
|---|---|
| CPU ready | Move the VM to a quieter host. Take away processors that it doesn't use |
| Memory | Move VMs. Remove memory limits |
| Disk | [Storage latency](decision-tree-storage-latency.md) |
| Network | [VM network issue](decision-tree-network.md) |

**Change one thing at a time**, then measure again.

## See also

- [VM slow decision tree](decision-tree-vm-slow.md)
- [CPU and memory contention](../../topics/scenarios/vm-cpu-memory-contention.md)
