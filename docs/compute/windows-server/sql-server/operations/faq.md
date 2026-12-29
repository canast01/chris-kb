---
tags:
  - windows
  - faq
  - operations
description: "Short answers about SQL Server versions, memory, availability groups, updates, jobs, slow queries after an upgrade, and backups."
---
# Microsoft SQL Server — Frequently Asked Questions

<div class="kb-summary">
Short answers about versions, memory, availability groups, updates and backups.

*Applies to: SQL Server 2019, 2022 and 2025 on Windows Server*
</div>

```d2
direction: right
a: "Choose a supported version"
b: "Test your backups"
c: "Update the secondaries first"
a -> b
b -> c
```

## General

**Q: Which version should I use for a new server?**
A: SQL Server 2025 or 2022, whichever your app supports. Support for 2016 ended in July 2026, unless you pay for extra security updates. See [Version history](../release-notes.md).

**Q: How do I see which version is running?**
A: Run `SELECT @@VERSION;`. It shows the version, the update and the edition.

## Configuration

**Q: How much memory should I give it?**
A: By default there's no limit, so SQL Server can use nearly all of it. Set `max server memory` and leave some for Windows. See [Set the memory](../deploy/index.md#set-the-memory).

**Q: How do I turn on availability groups?**
A: The servers must be in the same Windows cluster. Then turn on **Always On availability groups** for each one in SQL Server Configuration Manager, and restart SQL Server.

## Operations

**Q: How do I update an availability group with little downtime?**
A: Update the secondaries, fail over, then update the old primary. See [Update an availability group](install-upgrade.md#update-an-availability-group).

**Q: How do I add a database to an availability group?**
A: Set it to the full recovery model and take a full backup. Then use **Add Database** in Management Studio. Automatic seeding copies it for you.

**Q: Do I need to rebuild indexes every week?**
A: Usually not. Microsoft says to measure first, and to try updating statistics. See [Look after indexes](procedures.md#look-after-indexes-and-statistics).

## Troubleshooting

**Q: A job fails because its owner "does not have server access". Why?**
A: The owner's login was removed or can't be checked. Give the job to an account that won't leave, not to a person. Use the fewest rights that work.

**Q: Queries got slower after an upgrade. Where do I start?**
A: Look for changed plans in Query Store. If you raised the compatibility level, you can set it back while you investigate. See [After a version upgrade](install-upgrade.md#after-a-version-upgrade).

## Backup and Recovery

**Q: How often should I back up?**
A: Ask the owner how much data they can afford to lose. If it's 15 minutes, take log backups at least every 15 minutes.

**Q: Is an availability group a backup?**
A: No. A bad `DELETE` is copied to the other replicas too. You need backups as well.

**Q: Can I restore just one table?**
A: Not from a normal backup. Restore the database under a new name, then copy the rows. See [Get back one table](backup-restore.md#get-back-one-table).

## See also

- [SQL Server — Operations](index.md)
- [SQL Server — Troubleshooting](../troubleshooting/index.md)
