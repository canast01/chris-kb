---
tags:
  - azure
  - cli
  - storage
description: "Azure CLI commands for managed disks: list, enlarge, snapshot, create a disk from a snapshot, and find unused disks without deleting the wrong one."
---
# Disks & Snapshots

<div class="kb-summary">
Look at disks, make them larger, take a snapshot, and find disks that nobody uses. A disk can grow but never shrink.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

d: "Disk"
s: "Snapshot"
n: "New disk"
v: "Test VM"

d -> s: "az snapshot create"
s -> n: "az disk create --source"
n -> v: "attach and check"
```

## Look

```bash
az disk list --query "[].{name:name, group:resourceGroup, gb:diskSizeGB, sku:sku.name, state:diskState, vm:managedBy}" --output table
az snapshot list --query "[].{name:name, group:resourceGroup, gb:diskSizeGB, created:timeCreated}" --output table
```

| `diskState` | Meaning |
|---|---|
| `Attached` | A running VM uses it |
| `Reserved` | It belongs to a VM that's deallocated. **It isn't unused** |
| `Unattached` | No VM uses it. You still pay |

## Make a disk larger

1. Take a backup or a snapshot.
2. Check the size and the type:

    ```bash
    az disk show --resource-group <rg> --name <disk> --query "{gb:diskSizeGB, sku:sku.name, state:diskState}"
    ```

3. Enlarge it:

    ```bash
    az disk update --resource-group <rg> --name <disk> --size-gb 256
    ```

4. Enlarge the partition and the file system **in** the VM.

A data disk can often grow while the VM runs. For these, deallocate the VM first: OS disks, shared disks, and Standard or Premium SSD disks that grow from 4 TiB or less to more than 4 TiB.

**A disk can't get smaller.** You'd need a new disk and copy the data.

## Take a snapshot

```bash
az snapshot create --resource-group <rg> --name snap-<vm>-$(date +%Y%m%d) \
  --source <disk-id> --incremental true --tags owner=<team> delete-after=2027-01-31
```

- `--incremental true` stores only the changes. It's much cheaper.
- A snapshot of a running VM is like after a power failure. For databases, use [Azure Backup](../backup/index.md).
- Several disks of one VM don't fit together in time if you take them one by one. Use a restore point instead: `az restore-point --help`.
- A snapshot in the same subscription isn't a complete backup. Somebody who deletes the disk can delete the snapshot too.

## Go back to a snapshot

1. Create a **new** disk from it:

    ```bash
    az disk create --resource-group <rg> --name <new-disk> --source <snapshot-id> --sku Premium_LRS --zone 1
    ```

2. Attach it to a test VM and check the data.
3. For an OS disk, change the disk of the VM while it's deallocated: `az vm update --resource-group <rg> --name <vm> --os-disk <new-disk-id>`.
4. Keep the old disk for some weeks.

The new disk has to be in the same zone as the VM.

## Unused disks

```bash
az disk list --query "[?diskState=='Unattached'].{name:name, group:resourceGroup, gb:diskSizeGB, since:lastOwnershipUpdateTime, tags:tags}" --output table
```

This list is **a question, not a list to delete**. A disk without a VM can be the last copy of something. For each one:

1. Ask the owner. No owner? Look in the activity log and at the tags.
2. Check that Azure Site Recovery or a Kubernetes cluster doesn't use it.
3. Take a snapshot and keep it for 30 days. It's cheaper than the disk.
4. Delete **one** disk by its exact name, with a second person: `az disk delete -g <rg> -n <disk>`. Read the question.

A deleted disk can't be restored without a snapshot or backup.

## Sources

- [Enlarge disks on Linux](https://learn.microsoft.com/azure/virtual-machines/linux/expand-disks)
- [Incremental snapshots](https://learn.microsoft.com/azure/virtual-machines/disks-incremental-snapshots)
- [Find unattached disks](https://learn.microsoft.com/azure/virtual-machines/linux/find-unattached-disks)

## See also

- [Managed disks](../../storage/managed-disks/index.md)
- [Virtual Machines](../virtual-machines/index.md)
