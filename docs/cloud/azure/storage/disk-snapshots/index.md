---
tags:
  - azure
  - storage
description: "Azure disk snapshots: incremental or full, data that belongs together, restore a file or a whole server, copy to another region, and clean up safely."
---
# Azure Disk Snapshots

<div class="kb-summary">
A snapshot is a copy of a disk at one moment. It's good before a change. It's no replacement for a backup, because it's easy to delete.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

d: "Disk"
s: "Snapshot"
n: "New disk"
vm: "VM"

d -> s: "before the change"
s -> n: "if it went wrong"
n -> vm: "attach, or swap\nthe system disk"
```

## Snapshot or backup?

| | Snapshot | Azure Backup |
|---|---|---|
| For | A change today | Every day, for years |
| Several disks at the same moment | Only with a restore point | Yes |
| Protected from deletion | No | Yes, soft delete and immutable vault |
| Cleans up by itself | No | Yes |

For a VM with several disks, use a [restore point](https://learn.microsoft.com/azure/virtual-machines/virtual-machines-create-restore-points) or a backup. Single snapshots of several disks don't match each other, and a database can then be damaged.

## Take a snapshot

If possible, stop the application or the VM first. Otherwise the copy is like after a power cut.

```bash
DISK=$(az vm show --resource-group <rg> --name <vm> --query storageProfile.osDisk.managedDisk.id --output tsv)
az snapshot create --resource-group <rg> --name snap-<vm>-$(date +%Y%m%d) --source "$DISK" \
  --incremental true --tags owner=<team> reason=<ticket> delete-after=<date>

az snapshot show --resource-group <rg> --name <snapshot> \
  --query "{state:provisioningState, percent:completionPercent, incremental:incremental}"
```

**Always take incremental ones.** They store only changes and are kept in several zones where possible. Each one can still be restored alone, and you can delete older ones.

For **Premium SSD v2 and Ultra**, Azure copies the data in the background. You can use the snapshot only when it reaches 100%, unless you turned on [instant access](https://learn.microsoft.com/azure/virtual-machines/disks-instant-access-snapshots) when creating it. Wait for 100% before you begin a risky change.

## Restore

**Some files:** create a disk from the snapshot, attach it as an additional disk, copy the files.

**The whole system disk:**

1. Take a snapshot of the broken state too. You may need it.
2. Create a new disk in the **same zone** as the VM.
3. Stop the VM and swap the disk.

```bash
az disk create --resource-group <rg> --name <new-disk> --source <snapshot> --sku Premium_LRS --zone 1
az vm deallocate --resource-group <rg> --name <vm>
az vm update --resource-group <rg> --name <vm> --os-disk <new-disk>
az vm start --resource-group <rg> --name <vm>
```

4. Test. Keep the old disk for some days.

The new disk is slower at first, because its data arrives in the background.

A domain controller or a member of a cluster database must not simply be put back. Follow the instructions of the manufacturer.

## Copy to another region

```bash
az snapshot create --resource-group <target-rg> --name <copy> --location <target-region> \
  --source <snapshot-id> --incremental true --copy-start true
az snapshot show --resource-group <target-rg> --name <copy> --query completionPercent
```

This works only with incremental snapshots.

## Clean up

```bash
az snapshot list --query "sort_by([].{created:timeCreated, name:name, group:resourceGroup, reason:tags.reason, until:tags.\"delete-after\"}, &created)" --output table
```

Look at the list and ask the owners. **Don't delete by age with a script:** snapshots from Azure Backup are in this list too, usually in groups named `AzureBackupRG_…`. Leave them alone.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Too many snapshots | At most 500 incremental ones for each disk | Use Azure Backup |
| Too many at once | At most 7 in 5 minutes for each disk | Wait |
| Snapshot can't be moved to another group | Not possible for incremental ones | Copy it |
| Disk doesn't fit the VM | Other zone | Create the disk in the right zone |

## Sources

- [Incremental snapshots](https://learn.microsoft.com/azure/virtual-machines/disks-incremental-snapshots)
- [Swap the system disk](https://learn.microsoft.com/azure/virtual-machines/linux/os-disk-swap)
- [Copy to another region](https://learn.microsoft.com/azure/virtual-machines/disks-copy-incremental-snapshot-across-regions)

## See also

- [Disk commands](../../cli-reference/disks/index.md)
- [Azure Backup and DR](../../backup-dr/index.md)
