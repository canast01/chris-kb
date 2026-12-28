---
tags:
  - operations
  - troubleshooting
search:
  boost: 1.5
description: "A datastore is gone, full or slow, or a VM file is locked: how to find the cause and what not to do."
---
# Datastore Issues

<div class="kb-summary">
A datastore is gone, full or slow, or a file is locked. Find the cause without making it worse.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "What's wrong?" {shape: diamond}
b: "Gone"
c: "Full"
d: "Slow"
e: "File is locked"
b1: "Call the storage team.\nAPD or PDL?"
c1: "Make space safely"
d1: "Array or host?\nDAVG and KAVG"
e1: "Find the host\nthat holds the lock"

a -> b -> b1
a -> c -> c1
a -> d -> d1
a -> e -> e1
```

## Before you begin

- **Access:** vCenter, SSH to one affected host, and someone from the storage team
- **How big is it?** One host or all hosts, one datastore or all
- **Never format** a disk that vSphere offers as new. It may be your missing datastore

## The datastore is gone

```bash
esxcli storage core device list -d <device-id> | grep -i status
```

| Status | Meaning |
|---|---|
| `dead` or `dead timeout` | **APD:** all paths are down. It may come back |
| `not connected` | **PDL:** the array says that the device is gone |

The repair is almost always on the storage side. All steps: [Datastore inaccessible](../../topics/scenarios/storage-apd-datastore-inaccessible.md). Only some paths are missing? [Storage Path Validation](../runbooks/storage-path-validation.md).

## The datastore is full

VMs can stop when they need space and there's none. Find what grows, and make space in a safe order: [Datastore full](../../topics/scenarios/datastore-full-capacity-alarm.md).

List the snapshots:

```powershell
Get-Datastore '<datastore>' | Get-VM | Get-Snapshot | Select-Object VM, Name, Created, SizeGB | Sort-Object SizeGB -Descending
```

!!! danger "Deleting a snapshot needs free space too"
    On a full datastore, it can make things worse. Never delete snapshots in bulk or only because of their age: [Snapshot Cleanup](../runbooks/snapshot-cleanup.md).

A disk file without a VM isn't always rubbish. It can belong to a backup, a replica or a container. Ask first.

## The datastore is slow

Run `esxtop` on the host, and press `u` for the devices:

| Column | Meaning | Look at it when |
|---|---|---|
| `DAVG/cmd` | Time in the storage network and the array | Above **10 ms** for a longer time |
| `KAVG/cmd` | Time inside ESXi | Not close to **0** |
| `GAVG/cmd` | What the VM feels: DAVG + KAVG | Above **10 ms** for a longer time |

The 10 ms is Broadcom's general value ([KB 344099](https://knowledge.broadcom.com/external/article/344099)). Compare it with your own normal numbers.

- **DAVG is high:** ask the storage team to compare it with the array ([KB 393266](https://knowledge.broadcom.com/external/article/393266))
- **KAVG is high:** commands wait inside ESXi. Check the queue depth and the load on this host
- **Only at certain times:** look for backups, snapshot removal or replication

More: [Decision tree: storage latency](../../reference/quick-reference/decision-tree-storage-latency.md).

## A file is locked

*Failed to lock the file*, or *file is locked*. Another host or a backup still uses the file.

1. From ESXi 8.0 Update 2, the failed task shows who holds the lock: **VM → Monitor → Tasks**.
2. Or ask on a host ([KB 314365](https://knowledge.broadcom.com/external/article/314365)):

    ```bash
    vmfsfilelockinfo -p /vmfs/volumes/<datastore>/<vm>/<vm>-flat.vmdk
    ```

    If the VM has a snapshot, test the newest snapshot disk instead.

3. Go to that host, and see if the VM runs there:

    ```bash
    esxcli vm process list
    ```

4. **It runs there?** Then the VM isn't broken. Find out why vCenter shows it somewhere else.
5. **A backup server holds the disk?** Ask the backup team to end the job and detach the disk.
6. **Nothing uses it?** Collect logs and open a support case.

**Don't delete lock files**, and don't copy the disk to get around the lock.

## vSAN

vSAN has its own states and rules: [vSAN Degraded Objects](../runbooks/vsan-degraded-objects.md) and [vSAN Capacity Review](../runbooks/vsan-capacity-check.md).

## Verify

- [ ] Every host sees the datastore, with all paths
- [ ] There's enough free space
- [ ] The latency is back to normal
- [ ] VMs work, tested from the inside
- [ ] Backups run again

## See also

- [Storage latency](../../topics/storage-latency-troubleshooting/index.md)
- [Snapshot consolidation](../../topics/scenarios/vm-snapshot-consolidation-required.md)
- [Virtualization Troubleshooting](index.md)
