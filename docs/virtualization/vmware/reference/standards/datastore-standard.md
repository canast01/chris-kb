---
tags:
  - reference
  - vmware
description: "Example datastore standard: size, format, paths, free space limits and what to do with VMFS 5."
---
# Datastore Standard

<div class="kb-summary">
How to create datastores, how full they may get, and what to check.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

!!! note "This is an example to adapt"
    Names, numbers and times here are **a starting point, not rules from Broadcom**. Change them to fit your organization, and write down who approved them. Facts from Broadcom have a link.

```d2
direction: down

a: "New LUN or export"
b: "All hosts in the\ncluster can see it"
c: "At least 2 paths"
d: "Format: VMFS 6"
e: "Name and tag"
f: "Space alarm"

a -> b -> c -> d -> e -> f
```

## Settings

| Setting | Example rule | Why |
|---|---|---|
| Format | **VMFS 6** | The current version |
| Size | Up to about 20 TB | A smaller one is quicker to restore and move |
| Largest size | **64 TB** | Broadcom doesn't support more ([KB 410951](https://knowledge.broadcom.com/external/article/410951)) |
| Hosts | All hosts in the cluster | HA and vMotion need it |
| Paths | At least 2, over separate cards and switches | One can fail |
| Path choice | **What the storage vendor says** | Wrong settings can make it slow |

## Old VMFS 5 datastores

**You can't upgrade VMFS 5 to VMFS 6 in place** ([KB 316475](https://knowledge.broadcom.com/external/article/316475)). An older version of this page said that you can.

1. Create a new VMFS 6 datastore.
2. Move the VMs with [Storage vMotion](../../topics/scenarios/storage-vmotion-datastore-migration.md).
3. Check that the old one is really empty: templates, ISO files, logs and HA files too.
4. Unmount it on all hosts, then delete it. **Deleting can't be undone.**

## Free space

| Used | Example action |
|---|---|
| 75% | Plan more space, or move VMs |
| 85% | Do it now. Don't add new VMs |
| 95% | Emergency: [Datastore full](../../topics/scenarios/datastore-full-capacity-alarm.md) |

- **Thin disks can grow.** Add up what you promised, not only what's used
- The array can be full while the datastore still shows free space. **Watch both**
- vSAN has its own limits: [vSAN capacity](../../topics/scenarios/vsan-capacity-alarm.md)

## NFS

- Don't mix NFS 3 and NFS 4.1 for **the same** export. Their locks don't work together, and data can be damaged
- Use the same server name and path on every host, spelled the same way

## Before you use it

- [ ] Every host sees it, with all its paths
- [ ] You tested it: a VM starts there, and still works with one path off
- [ ] Name, tag, owner and space alarm are set
- [ ] A backup job covers it

## See also

- [Storage paths](../../operations/runbooks/storage-path-validation.md)
- [Naming standard](naming-standard.md)
