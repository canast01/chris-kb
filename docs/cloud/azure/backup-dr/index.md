---
tags:
  - azure
  - backup
  - disaster-recovery
description: "Azure backup and disaster recovery: which tool for which accident, the first steps, what to check every week, and links to all pages."
---
# Azure Backup and DR

<div class="kb-summary">
Two different tools: Azure Backup brings back data from last week. Site Recovery starts your servers in another region if the first one fails.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

vm: "Your VMs"
b: "Azure Backup\n(copies of days, months)"
s: "Site Recovery\n(copy of now)"
r1: "Get back\nan old state"
r2: "Continue in\nanother region"

vm -> b -> r1
vm -> s -> r2
```

## What helps against what?

| Accident | Backup | Site Recovery | [Zones](../compute/availability-zones/index.md) |
|---|---|---|---|
| Somebody deleted a file | **Yes** | No | No |
| Ransomware | **Yes**, if the backup is protected | Often no: it copies the damage too | No |
| A data center fails | Slow | Yes | **Yes** |
| A whole region fails | Slow, with a copy in the second region | **Yes** | No |

You need backup in every case. Site Recovery is an addition for servers that must run again within minutes.

## Start like this

1. Ask the owners: how much data may be lost (RPO), and how long may it take (RTO)?
2. Create a [vault](recovery-services-vault/index.md) and set its storage **before** the first backup.
3. Make a [policy](backup-policies/index.md) and assign servers with Azure Policy, so that new ones aren't forgotten.
4. Protect the vault from attackers: soft delete, immutability, two people for dangerous steps.
5. [Test a restore](restore-testing/index.md). A backup that was never tested is only a hope.

## Every week

- Which [jobs](backup-jobs/index.md) failed?
- Which servers have **no** backup?
- Is [replication](replication-health/index.md) healthy?

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="azure-backup/">
  <strong>Azure Backup</strong>
  <span>Turn it on, start a backup, restore</span>
</a>

<a class="kb-card" href="recovery-services-vault/">
  <strong>Recovery Services Vault</strong>
  <span>Where backups are kept, and how to protect them</span>
</a>

<a class="kb-card" href="backup-policies/">
  <strong>Backup Policies</strong>
  <span>How often, and how long to keep</span>
</a>

<a class="kb-card" href="backup-jobs/">
  <strong>Backup Jobs</strong>
  <span>Find failed jobs and their cause</span>
</a>

<a class="kb-card" href="restore-testing/">
  <strong>Restore Testing</strong>
  <span>Prove that a restore works</span>
</a>

<a class="kb-card" href="azure-site-recovery/">
  <strong>Azure Site Recovery</strong>
  <span>Copy servers to a second region</span>
</a>

<a class="kb-card" href="replication-health/">
  <strong>Replication Health</strong>
  <span>Is the copy up to date?</span>
</a>

<a class="kb-card" href="failover/">
  <strong>Failover</strong>
  <span>Test it, and do it in an emergency</span>
</a>

<a class="kb-card" href="failback/">
  <strong>Failback</strong>
  <span>Go back to the first region</span>
</a>

</div>

## Sources

- [Azure Backup](https://learn.microsoft.com/azure/backup/backup-overview)
- [Site Recovery](https://learn.microsoft.com/azure/site-recovery/site-recovery-overview)

## See also

- [Azure Disk Snapshots](../storage/disk-snapshots/index.md)
- [Azure Storage Accounts](../storage/storage-accounts/index.md)
