---
tags:
  - azure
  - cli
  - backup
description: "Azure CLI commands for Azure Backup: failed jobs, VMs without backup, backup now, recovery points, and restoring disks to a new resource group."
---
# Azure CLI — Backup & Recovery

<div class="kb-summary">
Check that backups run, start one by hand, and restore a VM next to the old one. A restore to a new place is always safer than over the original.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

v: "VM"
s: "Snapshot\n(fast, some days)"
r: "Recovery Services\nvault"
n: "New disks in a\ntest group"

v -> s -> r: "daily"
r -> n: "restore"
```

## Did the backups work?

```bash
az backup vault list --query "[].{name:name, group:resourceGroup}" --output table

az backup job list --resource-group <rg> --vault-name <vault> --status Failed \
  --query "[].{vm:properties.entityFriendlyName, what:properties.operation, start:properties.startTime}" --output table

az backup item list --resource-group <rg> --vault-name <vault> --backup-management-type AzureIaasVM --workload-type VM \
  --query "[].{vm:properties.friendlyName, state:properties.protectionState, last:properties.lastBackupTime, result:properties.lastBackupStatus}" --output table
```

Also look at the time of the last backup. A backup that was never started doesn't show up as failed.

Does this VM have a backup at all? No output means **no**:

```bash
az backup protection check-vm --vm <vm-resource-id>
```

## Turn on backup for a VM

```bash
az backup policy list --resource-group <rg> --vault-name <vault> --query "[].name" --output tsv
az backup protection enable-for-vm --resource-group <rg> --vault-name <vault> --vm <vm-resource-id> --policy-name <policy>
```

The vault has to be in the same region as the VM.

## Back up now

Do this before a risky change:

```bash
az backup protection backup-now --resource-group <rg> --vault-name <vault> \
  --backup-management-type AzureIaasVM --workload-type VM \
  --container-name <vm> --item-name <vm> --retain-until 31-01-2027

az backup job list --resource-group <rg> --vault-name <vault> --status InProgress --output table
```

The date is **day-month-year**. The snapshot is there after some minutes. The copy into the vault can take hours.

## Restore a VM

**Step 1: choose the time.** Before an attack or a mistake, not after it.

```bash
az backup recoverypoint list --resource-group <rg> --vault-name <vault> \
  --backup-management-type AzureIaasVM --workload-type VM --container-name <vm> --item-name <vm> \
  --query "[].{name:name, time:properties.recoveryPointTime, type:properties.recoveryPointType}" --output table
```

**Step 2: restore the disks into an empty test group.** This changes nothing on the original:

```bash
az backup restore restore-disks --resource-group <rg> --vault-name <vault> \
  --container-name <vm> --item-name <vm> --rp-name <recovery-point> \
  --storage-account <account> --target-resource-group rg-restore-test
az backup job list --resource-group <rg> --vault-name <vault> --operation Restore --output table
```

The storage account has to be in the same region as the vault. It gets the settings of the VM and a template.

**Step 3: create a VM from the disks**, in a network **without** a connection to production. Two servers with the same name confuse Active Directory and applications.

**Step 4: check the data with the owner.** Only then switch over.

!!! danger "OriginalLocation replaces the disks"
    `--restore-mode OriginalLocation` puts the restored disks into the existing VM. Use it only if the owner agrees and a restore elsewhere has worked.

To get only some files back, use "File Recovery" in the portal. It's faster than a complete restore.

## Protect the backups

```bash
az backup vault show --resource-group <rg> --name <vault> \
  --query "properties.{security:securitySettings, redundancy:redundancySettings}"
```

Turn on immutability and multi-user authorization for important vaults. Then one stolen account can't delete the backups. Never stop protection together with deleting the data to "clean up" an error.

## Sources

- [Restore a VM with the Azure CLI](https://learn.microsoft.com/azure/backup/tutorial-restore-disk)
- [az backup](https://learn.microsoft.com/cli/azure/backup)
- [Security of backups](https://learn.microsoft.com/azure/backup/security-overview)

## See also

- [Azure Backup](../../backup-dr/azure-backup/index.md)
- [Restore testing](../../backup-dr/restore-testing/index.md)
