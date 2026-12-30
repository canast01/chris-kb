---
tags:
  - dell
  - operations
description: "Restore backups from Dell PowerProtect Data Domain, and what to check before a failover or failback."
---
# Data Domain — Backup & Restore

<div class="kb-summary">
How to restore from Data Domain, and how to protect the newest backups in a disaster.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Data Domain — Backup & Restore](../../../../../assets/storage-dell-data-domain-operations-backup-restore.svg)

## Before you begin

- **Access:** an account with only the rights you need
- **Timing:** use an approved change window for anything that changes settings or could interrupt backups
- **People:** tell the backup team first, and know how to reach Dell support
- **Record:** save what you see before and after in the change record

---

!!! danger "Don't restart cleaning just because a restore has finished"
    First, have the data owner check the restored data. Use [the cleaning checks](procedures.md#running-cleaning) first. If the file system is read-only, **don't make it writable to clear an error**. Find out why, and contact Dell support. This is a general safety rule, not a Dell procedure.

## Restore a backup

**Restore with the backup software that wrote the backup.** Data Domain only stores the data.

1. Ask the data owner what to restore, and from which date.
2. Check that the system is healthy and that cleaning isn't removing data you need. See [Health Checks](health-checks.md).
3. Restore to a **separate place**, not over the live data.
4. Have the data owner check the result.
5. Record how long it took.

## If a restore is slow

- Check whether cleaning, replication or a disk rebuild is running
- Check the network between Data Domain and the backup server
- Ask the backup team how many restores are running at once

If cleaning might be removing data you need, contact Dell support **right away**.

## MTree Replication as a Restore Source (DR Scenario)

In a DR scenario where the primary DD is unavailable, backup data can be restored directly from the DR (destination) DD.

### Before a Failover or Failback

!!! danger "Failback can overwrite backups made after the failover"
    Once backups are written to the DR system, the original system no longer has the newest data. Replicating in the original direction can overwrite those newer backups. **Don't resync until they're protected and Dell Support has confirmed the direction.** Zero lag doesn't prove that the right copy was kept.

1. Contact your incident lead, backup team and Dell Support. Agree on who can approve the failover or failback.
2. Make sure the original system can't accept new backups while the DR system is in use.
3. List the backups that exist on only one system, and protect them before any replication change.
4. Follow the Dell and backup software guides for your exact versions. Plan how to undo each step.
5. Before relying on either copy, run a test restore. A successful sign-in or a connected client doesn't prove that the data can be restored.

*This is a general safety rule, not a Dell procedure. We don't have the Dell guide for this section yet, so follow the Dell guide for your exact DD OS version.*

## Save the system's settings

Dell's guide explains how to save and restore the system's own settings. The commands that were here weren't checked. **Restoring settings can replace the current ones**, so only do it with Dell support.

---

## Verify

- The data owner has checked the restored data
- Nothing was written over the live data
- Backups are running again

---

## See also

- [Data Domain — Procedures](../procedures/)
- [Data Domain — Health Checks](../health-checks/)
- [Data Domain — Common Issues](../../troubleshooting/common-issues/)
