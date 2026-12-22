---
tags:
  - azure
  - backup
  - disaster-recovery
description: "Azure Backup for VMs: turn it on, start a backup now, the three kinds of consistency, find servers without backup, restore a disk, and stop without losing data."
---
# Azure Backup

<div class="kb-summary">
Azure Backup makes copies of VMs, databases and file shares, and keeps them in a vault that's separate from your servers.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

vm: "VM"
s: "Snapshot\n(some days)"
v: "Vault\n(weeks, years)"
r2: "Second region"

vm -> s: "minutes"
s -> v: "hours"
v -> r2: "if geo-redundant"
s -> vm: "fast restore"
```

## How it works

1. Azure makes a snapshot of all disks. The VM keeps running.
2. The data is copied into the vault. That can take hours.
3. A restore from the snapshot is fast, one from the vault is slow. How long snapshots stay is part of the [policy](../backup-policies/index.md).

## Turn it on

```bash
az backup protection enable-for-vm --resource-group <rg-vault> --vault-name <vault> --vm <vm-id> --policy-name <policy>
az backup protection backup-now --resource-group <rg-vault> --vault-name <vault> --container-name <vm> --item-name <vm> \
  --backup-management-type AzureIaasVM --retain-until 31-01-2027
```

Start the first one by hand, and look whether it works. The date is written day-month-year.

The vault must be in the **same region** as the VM.

## How good is the copy?

| Kind | Meaning | When |
|---|---|---|
| Application consistent | Programs wrote everything to disk first | Windows with VSS. Linux with your own scripts |
| File system consistent | Files are complete | Linux, normally |
| Crash consistent | As if somebody had pulled the plug | VM was off, or the agent didn't answer |

Look at the column in the list of recovery points. If a Windows server is always "crash consistent", something is wrong with VSS.

**Databases:** a copy of the VM isn't enough for an important database. Use the backup for SQL Server or SAP HANA in the VM. It also saves the log, for example every 15 minutes.

## Who has no backup?

In **Resource Graph Explorer**:

```kusto
resources
| where type == "microsoft.compute/virtualmachines"
| extend vmId = tolower(id)
| join kind=leftouter (
    recoveryservicesresources
    | where type == "microsoft.recoveryservices/vaults/backupfabrics/protectioncontainers/protecteditems"
    | extend vmId = tolower(tostring(properties.sourceResourceId))
    | project vmId, lastBackup = properties.lastBackupTime
  ) on vmId
| where isempty(vmId1)
| project name, resourceGroup, location
```

So that nobody is forgotten, use the built-in policies of Azure Policy with the name "Configure backup on virtual machines …".

## Restore

```bash
az backup recoverypoint list --resource-group <rg-vault> --vault-name <vault> --container-name <vm> --item-name <vm> \
  --backup-management-type AzureIaasVM --query "[].{name:name, time:properties.recoveryPointTime, kind:properties.recoveryPointType}" --output table

az backup restore restore-disks --resource-group <rg-vault> --vault-name <vault> --container-name <vm> --item-name <vm> \
  --rp-name <name> --storage-account <account> --target-resource-group <rg-restore>
```

This creates **new** disks and changes nothing on the running VM.

| You need | Way |
|---|---|
| Some files | Portal: **File recovery**. The backup appears as a drive |
| Compare first | Restore as a new VM in a separate network |
| The same VM with old disks | "Replace existing". Azure first makes a snapshot of the present disks |
| VM was deleted | New VM |
| Region failed | Restore in the second region, if the vault has *Cross Region Restore* |

!!! warning "Not into the same network"
    A restored copy of a running server has the same name and the same programs. In the same network, it could send mails twice or disturb the domain. Use a separate network for tests.

## Stop the backup

Choose **"Stop backup and retain backup data"**. The old copies stay, and you can turn it on again:

```bash
az backup protection disable --resource-group <rg-vault> --vault-name <vault> --container-name <vm> --item-name <vm> \
  --backup-management-type AzureIaasVM
```

Before you delete a VM: does somebody still need its backup? They stay in the vault and cost money until you decide.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| `UserErrorGuestAgentStatusUnavailable` | VM agent doesn't answer | Restart the agent, update it |
| `ExtensionSnapshotFailedNoNetwork` | VM can't be reached by the snapshot program | Agent, network, disk full |
| `UserErrorRpCollectionLimitReached` | Too many old snapshots, or a lock on the group | Remove the lock from the group `AzureBackupRG_…` |
| Ultra Disk or Premium SSD v2 isn't accepted | Standard policy | Enhanced policy |

## Sources

- [Backup of VMs](https://learn.microsoft.com/azure/backup/backup-azure-vms-introduction)
- [Restore VMs](https://learn.microsoft.com/azure/backup/backup-azure-arm-restore-vms)
- [Errors](https://learn.microsoft.com/azure/backup/backup-azure-troubleshoot-vm-backup-fails-snapshot-timeout)
- [Queries for Resource Graph](https://learn.microsoft.com/azure/backup/query-backups-using-azure-resource-graph)

## See also

- [Restore Testing](../restore-testing/index.md)
- [Backup Jobs](../backup-jobs/index.md)
