---
tags:
  - reference
  - vmware
description: "Storage is slow: find out if the delay is in the host, the network or the storage, and what else is running."
---
# Decision Tree: Storage Latency

<div class="kb-summary">
Disks are slow. Find out **where** the delay is: in the host, or behind it.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Who is slow?" {shape: diamond}
b: "One VM: snapshots,\nbackup, the guest"
c: "One host: its cards,\npaths and cables"
d: "All on one datastore"
e: "Is it vSAN?" {shape: diamond}
f: "Skyline Health,\nresync, capacity"
g: "DAVG or KAVG high?" {shape: diamond}
h: "DAVG: array or\nstorage network"
i: "KAVG: queue\nin the host"

a -> b
a -> c
a -> d
d -> e
e -> f: yes
e -> g: no
g -> h
g -> i
```

## Measure

On the host of a slow VM, start `esxtop` and press `u`:

| Column | The delay is in |
|---|---|
| **DAVG/cmd** | The storage, or the way to it |
| **KAVG/cmd** | The host itself. Normally close to 0 |
| **GAVG/cmd** | Both together. This is what the VM feels |

**Compare it with a normal day.** What's normal depends on your storage. For NFS and vSAN datastores, use the performance charts in vCenter instead.

## What else is running?

- **A backup, or a snapshot being deleted?** Wait for it if you can
- **A vSAN resync?** This only reads:

    ```bash
    esxcli vsan debug resync summary get
    esxcli vsan health cluster list
    ```

    vSAN slows a resync down by itself when VMs need the disks. **Don't limit it by hand** unless Broadcom support asks for it: a slower repair leaves your data at risk for longer.

- **A full datastore, or a full vSAN disk?** Check the space

## Where to go next

| Result | Go to |
|---|---|
| The datastore is slow | [The datastore is slow](../../operations/troubleshooting/datastore-inaccessible.md#the-datastore-is-slow) |
| Paths are lost | [Storage path loss](../../topics/scenarios/storage-apd-datastore-inaccessible.md) |
| vSAN disk or object problem | [vSAN disk failure](../../topics/scenarios/vsan-disk-component-failure.md) |
| vSAN is full | [vSAN capacity alarm](../../topics/scenarios/vsan-capacity-alarm.md) |
| Snapshots | [Snapshot quick reference](snapshot-quick-reference.md) |

## See also

- [VM performance is poor](../../topics/scenarios/vm-performance-degraded.md)
- [Escalation checklist](escalation-checklist.md)
