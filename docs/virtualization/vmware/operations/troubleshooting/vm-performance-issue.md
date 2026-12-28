---
tags:
  - operations
  - troubleshooting
search:
  boost: 1.5
description: "A VM is slow, does not start, or its disk is full: which number to look at and what to change."
---
# VM Performance Issues

<div class="kb-summary">
A VM is slow, doesn't start, or its disk is full. Find out which resource is short.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "VM is slow"
b: "Is it slow inside\nthe guest too?" {shape: diamond}
c: "Look at the application\nor the network"
d: "Which number is high?" {shape: diamond}
cpu: "CPU ready:\nhost is too busy"
mem: "Swap or balloon:\nmemory is short"
disk: "DAVG or KAVG:\nstorage is slow"

a -> b
b -> c: no
b -> d: yes
d -> cpu
d -> mem
d -> disk
```

## Before you begin

- **Ask:** since when, all the time or at certain hours, and what changed?
- **Compare** with a normal day: **VM → Monitor → Performance → Advanced**
- **Look inside the guest** too. A busy process there isn't a vSphere problem
- **Access:** vCenter, and SSH to the host for `esxtop`

## The VM is slow: CPU

In `esxtop`, press `c`, and look at `%RDY`. That's the time the VM **waited** for a processor.

| `%RDY` for each vCPU | Meaning |
|---|---|
| Below 5% | Normal ([KB 304594](https://knowledge.broadcom.com/external/article/304594)) |
| 5 to 10% | Look closer |
| Above 10% | The VM waits too long ([KB 308290](https://knowledge.broadcom.com/external/article/308290)) |

**`esxtop` shows the sum of all vCPUs** ([KB 387750](https://knowledge.broadcom.com/external/article/387750)). So divide by the number of vCPUs. A VM with 8 vCPUs and 40% has 5% for each.

- `%MLMTD` above 0: somebody set a **CPU limit**. Remove it if nobody needs it
- `%CSTP` above 3: the VM probably has too many vCPUs
- Otherwise, move the VM to a less busy host

More vCPUs don't help a VM that waits. Often, **fewer** do.

## The VM is slow: memory

In `esxtop`, press `m`:

| Column | Meaning |
|---|---|
| `MCTLSZ` | ESXi takes memory back from the guest (balloon) |
| `SWCUR` | Memory that has been swapped. It can be left over from earlier |
| `SWR/s`, `SWW/s` | ESXi is swapping **now**. This makes the VM very slow |

1. Is there a **memory limit** on the VM or its resource pool? Check this first, if the host still has free memory.
2. Move VMs to a host with more free memory.
3. Check that VMware Tools runs. Ballooning needs it, and it's much better than swapping.

## The VM is slow: disk

In `esxtop`, press `u`. High `DAVG` means the storage, high `KAVG` means the host: [The datastore is slow](datastore-inaccessible.md#the-datastore-is-slow).

Also check for snapshots. Old, large ones slow a VM down:

```powershell
Get-VM '<vm>' | Get-Snapshot | Select-Object Name, Created, SizeGB
```

## The VM doesn't start

The failed task tells you why:

| Error | Do this |
|---|---|
| *Insufficient resources to satisfy configured failover level* | HA keeps this space for a host failure: [HA admission control](../../topics/scenarios/ha-admission-control-breach.md) ([KB 421814](https://knowledge.broadcom.com/external/article/421814)) |
| *Insufficient resources* | Check reservations, and the free space on the datastore. The swap file needs space too ([KB 389685](https://knowledge.broadcom.com/external/article/389685)) |
| *Failed to lock the file* | [A file is locked](datastore-inaccessible.md#a-file-is-locked) |
| *Cannot open the disk*, or *file not found* | Is the datastore there? Don't edit disk files by hand. Go to support |
| *Another task is already in progress* | Wait for the snapshot or backup task |

All known errors: [KB 323188](https://knowledge.broadcom.com/external/article/323188).

## The VM has no network

Go to [Network Connectivity](network-connectivity-issue.md#a-vm-has-no-network).

## The disk in the guest is full

Clean up first. To find what uses the space on Linux:

```bash
du -xh / 2>/dev/null | sort -rh | head -20
```

**To make the disk bigger:**

1. Make a backup.
2. **Remove all snapshots of the VM.** You can't resize a disk that has them.
3. Check that the VM can be resized while it runs. This depends on the disk controller: PVSCSI from vSphere 7.0, NVMe from 8.0 Update 1. If not, switch it off ([KB 425168](https://knowledge.broadcom.com/external/article/425168)).
4. **Edit Settings → Hard disk**, and enter the new **total** size. The VM may pause for a moment.
5. Make the partition bigger inside the guest ([KB 323136](https://knowledge.broadcom.com/external/article/323136)).

You can't make a disk smaller again, so don't make it bigger than needed.

## VMware Tools

```powershell
Get-VM | Where-Object { $_.PowerState -eq 'PoweredOn' } |
  Select-Object Name, @{N='Tools';E={$_.ExtensionData.Guest.ToolsRunningStatus}}, @{N='Version';E={$_.ExtensionData.Guest.ToolsVersionStatus2}}
```

On Linux, update `open-vm-tools` with the package manager. An update of Tools on Windows may need a restart, so ask the owner.

## Verify

- [ ] The users say that it's fast again
- [ ] The number that was high is normal, also at the busy time of day
- [ ] You changed **one** thing at a time, and wrote it down

## See also

- [VM performance checks](../../reference/quick-reference/vm-performance-checks.md)
- [Decision tree: slow VM](../../reference/quick-reference/decision-tree-vm-slow.md)
- [Virtualization Troubleshooting](index.md)
