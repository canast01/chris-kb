---
tags:
  - azure
  - backup
  - disaster-recovery
description: "Azure Backup jobs: list the failed ones, read the reason, start a backup again, get an alert, and know the most common errors."
---
# Backup Jobs

<div class="kb-summary">
Every backup and every restore is a job. Look every day which ones failed, and why.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

j: "Job failed"
e: "Read the error"
a: "Agent, network,\nfull disk"
l: "Lock, limit,\nright"
r: "Start again"

j -> e
e -> a -> r
e -> l -> r
```

## What failed?

```bash
az backup job list --resource-group <rg> --vault-name <vault> --status Failed \
  --query "[].{server:properties.entityFriendlyName, what:properties.operation, start:properties.startTime, name:name}" --output table
```

`--status` also knows `Completed`, `InProgress`, `CompletedWithWarnings` and `Cancelled`. For a period, add `--start-date 01-12-2026 --end-date 07-12-2026`, written day-month-year.

Why?

```bash
az backup job show --resource-group <rg> --vault-name <vault> --name <job-name> \
  --query "properties.errorDetails[].{code:errorCode, text:errorString, advice:recommendations}"
```

Many vaults at once: **Resiliency** in the portal (its earlier name was *Business Continuity Center*).

## Start it again

```bash
az backup protection backup-now --resource-group <rg> --vault-name <vault> --container-name <vm> --item-name <vm> \
  --backup-management-type AzureIaasVM --retain-until 31-01-2027
az backup job wait --resource-group <rg> --vault-name <vault> --name <job-name> --timeout 7200
```

Only after you've solved the cause. Otherwise it fails again.

Stop a job: `az backup job stop`. This makes sense only if it disturbs the server. The backup is then missing.

## Get an alert

Azure Monitor makes an alert by itself if a backup fails, and always when somebody deletes backup data. But **nobody gets a message** until you connect it: **Monitor** → **Alerts** → **Alert processing rules** → choose the vault → add your action group.

Test it. An alert to a mailbox that nobody reads is of no use.

## Alarm if there's no job at all

A backup that never starts doesn't fail. So also ask: who has had no good backup for two days? With the log *Azure Backup Reporting Data*:

```kusto
AddonAzureBackupJobs
| where JobOperation == "Backup" and JobStatus == "Completed"
| summarize LastGood = max(TimeGenerated) by BackupItemUniqueId
| where LastGood < ago(2d)
```

It finds only servers that had a backup at some time. For servers that never had one, see [Azure Backup](../azure-backup/index.md#who-has-no-backup).

## Common errors

| Error | Cause | Solution |
|---|---|---|
| `UserErrorGuestAgentStatusUnavailable` | VM agent isn't running | Linux: `systemctl restart walinuxagent` or `waagent`. Windows: service *WindowsAzureGuestAgent* |
| `ExtensionSnapshotFailedNoNetwork` | Snapshot program gets no answer | Restart the agent, look at the disk space |
| `ExtentionOperationFailedForManagedDisks` | VSS on Windows, or a full disk | `vssadmin list writers` must show no errors |
| `UserErrorRpCollectionLimitReached` | Old snapshots can't be deleted | Remove the lock from the group `AzureBackupRG_…` |
| `UserErrorKeyVaultPermissionsNotConfigured` | Encrypted VM | Give the backup service access to the key vault |
| Runs for more than 24 hours | First copy, much changed data, or slow disk | Wait for the first one. Then other times |
| `CompletedWithWarnings` | Copy exists, but often only crash consistent | Read the warning, repair VSS |

## Sources

- [Errors with VMs](https://learn.microsoft.com/azure/backup/backup-azure-vms-troubleshoot)
- [Agent and extension](https://learn.microsoft.com/azure/backup/backup-azure-troubleshoot-vm-backup-fails-snapshot-timeout)
- [Alerts](https://learn.microsoft.com/azure/backup/backup-azure-monitoring-alerts)
- [Tables for logs](https://learn.microsoft.com/azure/backup/backup-azure-reports-data-model)

## See also

- [Azure Backup](../azure-backup/index.md)
- [Azure monitoring](../../monitoring/index.md)
