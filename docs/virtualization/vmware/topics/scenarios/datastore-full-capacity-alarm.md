---
tags:
  - scenarios
  - vmware
description: "A VMFS, NFS or vSAN datastore is full or nearly full: get space back safely, then find out what filled it."
---
# Datastore Full / Capacity Alarm

<div class="kb-summary">
A datastore is full, or nearly full. Get space back safely, then find out what filled it.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

**When a datastore is full, VMs with thin disks or snapshots stop.** Other VMs keep running.

```d2
direction: down

a: "Datastore alarm"
b: "How much is free?" {shape: diamond}
c: "Move a VM away, or\nadd space. Do this now"
d: "Find what grows"
e: "Snapshots"
f: "Thin disks"
g: "Forgotten files"
h: "Fix the cause"

a -> b
b -> c: "almost nothing"
b -> d: "some"
c -> d
d -> e
d -> f
d -> g
e -> h
f -> h
g -> h
```

## How urgent is it?

| Free space | Meaning |
|---|---|
| Below 20% | Plan now. Alarm at 80% used ([KB 318856](https://knowledge.broadcom.com/external/article/318856)) |
| Below 10% | Hosts can become slow or stop responding ([KB 343612](https://knowledge.broadcom.com/external/article/343612)) |
| 200 MB | Act at once |
| 100 MB | Critical |
| VM shows *There is no more space for virtual disk* | It has stopped. See below |

**vSAN is different.** It needs much more free space, and has its own thresholds: [vSAN capacity](../../operations/runbooks/vsan-capacity-check.md), [vSAN capacity alarm](vsan-capacity-alarm.md).

## Step 1: Get space quickly

From safest to riskiest:

1. **Add space.** Expand the LUN on the array, then increase the datastore: **Actions → Increase Datastore Capacity**.
2. **Move a VM away** with Storage vMotion. Choose one **without** snapshots.

    ```powershell
    Move-VM -VM '<vm>' -Datastore (Get-Datastore '<target>') -WhatIf
    ```

    Check the output, then run it again without `-WhatIf`.

3. **Delete files that you know,** such as old ISO images and log bundles.
4. **Shut down a VM** that nobody needs now. Its swap file is freed.

!!! danger "Not first: deleting snapshots"
    Removing a snapshot needs free space too. Broadcom advises 1.5 times the size of the snapshot ([KB 392530](https://knowledge.broadcom.com/external/article/392530)). On a full datastore it can fail and stop the VM. Make space first, then use the [Snapshot Cleanup Runbook](../../operations/runbooks/snapshot-cleanup.md).

## Step 2: Start the stopped VMs

A stopped VM shows a question in the vSphere Client. When there is space again, choose **Retry**. Do this before anything else on that VM. *Cancel* switches it off.

## Step 3: What filled it?

```powershell
Get-VM -Datastore '<datastore>' | Get-Snapshot |
  Sort-Object SizeGB -Descending | Select-Object -First 20 VM, Name, SizeGB, Created
```

```powershell
Get-VM -Datastore '<datastore>' |
  Sort-Object UsedSpaceGB -Descending | Select-Object -First 20 Name, UsedSpaceGB, ProvisionedSpaceGB
```

| Cause | Sign | Fix |
|---|---|---|
| Snapshots | Old or large ones in the first list | [Snapshot Cleanup](../../operations/runbooks/snapshot-cleanup.md) |
| Thin disks grow | Provisioned is much more than the datastore has | Move VMs, or add space |
| Backup left files behind | *Consolidation is required* | [Consolidation](vm-snapshot-consolidation-required.md) |
| Forgotten files | Folders without a VM | Read the warning below |
| Guest deleted data, but the datastore stays full | Space isn't given back | Ask the storage team about space reclamation (UNMAP) |

!!! danger "Files without a VM aren't always rubbish"
    They can belong to a template, a replica, a container volume, a backup or a VM in another vCenter. Ask, make a backup, wait. **Only then** delete.

## Verify

- [ ] At least 20% is free again
- [ ] No VM waits for an answer, and all of them work
- [ ] No VM needs consolidation
- [ ] The growing VM or job is found, and has an owner

## Prevent it

- Alarms at 80%, and again earlier than your order time for new storage
- A weekly snapshot list
- A limit for how much thin storage you give out: provisioned compared with real size

## See also

- [Datastore inventory](../../reference/inventory/datastore-inventory.md)
- [Storage vMotion](storage-vmotion-datastore-migration.md)
- [Capacity planning](capacity-planning.md)
- [Scenarios](index.md)
