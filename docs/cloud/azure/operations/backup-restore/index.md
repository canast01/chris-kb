---
tags:
  - azure
  - operations
description: "Azure restore by case: file, VM, disk, blob, Azure Files share, database, Key Vault, and what to do first so you do not make it worse."
---
# Azure — Backup & Restore

<div class="kb-summary">
Something is gone. Find out which kind of backup you have, and get it back next to the original.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

s: "Stop:\nwho did what?"
f: "Which backup\nis there?"
n: "Restore\nnext to it"
c: "Compare"
u: "Switch over"

s -> f -> n -> c -> u
```

## Before you begin

- **Don't overwrite the original.** Restore next to it, compare, and then switch.
- If it was an attack: first [disconnect](../../security/index.md#an-attack), then restore. Otherwise you bring the attacker back.
- Role *Backup Operator* at the vault, and rights at the target.

## What is gone?

| What | Way back | Page |
|---|---|---|
| File in a VM | File recovery from the backup of the VM | [Azure Backup](../../backup-dr/azure-backup/index.md) |
| Whole VM | Restore disks, build a new VM from them | below |
| Blob | Soft delete, versions | [Blob Storage](../../storage/blob-storage/index.md) |
| File in Azure Files | Snapshot | [Azure Files](../../storage/azure-files/index.md) |
| SQL database | Point in time, usually the last 7 days | below |
| Secret or key | Soft delete of the vault | [Key Vault](../../security/key-vault/index.md) |
| Account in Entra ID | 30 days in the recycle bin | [Entra ID](../../identity/entra-id/index.md) |
| Resource without backup | Build new from Bicep or Terraform | [Activity Log](../../monitoring/activity-log/index.md) shows what it was |

## Restore a VM

```bash
# Which points are there?
az backup recoverypoint list --vault-name <vault> --resource-group <vault-rg> --backup-management-type AzureIaasVM \
  --container-name <vm> --item-name <vm> --query "[].{point:name, time:properties.recoveryPointTime}" --output table

# Put the disks into another resource group
az backup restore restore-disks --vault-name <vault> --resource-group <vault-rg> --container-name <vm> --item-name <vm> \
  --rp-name <point> --storage-account <account-in-the-same-region> --target-resource-group rg-restore

# How far is it?
az backup job list --vault-name <vault> --resource-group <vault-rg> --operation Restore --output table
```

Start the restored VM first in a network **without a connection** to the old one. Two servers with the same name in the same domain cause trouble.

## Restore a SQL database

```bash
az sql db restore --resource-group <rg> --server <server> --name <database> --dest-name <database>-restored --time "2026-12-20T13:10:00"
```

The time is UTC. It always becomes a **new** database next to the old one.

## Verify

- Open the application and look at data from **just before** the loss.
- Compare number of rows or files with the original.
- The restored server has a backup of its own again. That isn't automatic.
- Write down how long it took. That's your real RTO.

## Sources

- [Restore VMs](https://learn.microsoft.com/azure/backup/backup-azure-arm-restore-vms)
- [Files from a VM](https://learn.microsoft.com/azure/backup/backup-azure-restore-files-from-vm)
- [SQL Database](https://learn.microsoft.com/azure/azure-sql/database/recovery-using-backups)

## See also

- [Azure Backup](../../backup-dr/azure-backup/index.md)
- [Restore Testing](../../backup-dr/restore-testing/index.md)
