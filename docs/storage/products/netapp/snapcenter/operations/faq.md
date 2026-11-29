---
tags:
  - netapp-snapcenter
  - faq
  - operations
description: "Answers to common questions about SnapCenter versions, backups, restores and upgrades."
---
# NetApp SnapCenter — Frequently Asked Questions

<div class="kb-summary">
Answers to common questions about SnapCenter versions, backups, restores and upgrades.

*Applies to: NetApp SnapCenter 6.2*
</div>
![NetApp SnapCenter — Frequently Asked Questions](../../../../../assets/storage-netapp-snapcenter-operations-faq.svg)

## General

**Q: Which version should I use?**
A: NetApp recommends **6.2.3**. Don't go straight to it without checking [NetApp's upgrade table](https://docs.netapp.com/us-en/snapcenter/release-notes/upgrade-path.html).

## Configuration

**Q: How long should I keep backups?**
A: Use your recovery and legal requirements, and check primary and secondary copies
separately. Don't rely on a default setting.

**Q: Does the SQL Server plug-in use VSS?**
A: No. It uses Microsoft's VDI framework, and needs **sysadmin** rights in SQL Server.

**Q: Is there a limit on how many scheduled jobs can run at once?**
A: Not by default. Since 6.0.1, you can set `JobConcurrencyThreshold`. If you do, some
backups may start late. See [NetApp's monitoring guide](https://docs.netapp.com/us-en/snapcenter/admin/concept_monitor_jobs_schedules_events_and_logs.html).

## Operations

**Q: Will missed backups run again after an upgrade?**
A: Don't count on it. Agree on the gap in backups first, then run and check new backups.

**Q: How do I add a host?**
A: Use the [host steps](procedures.md#add-a-host-and-install-plugin).

## Troubleshooting

**Q: Should I restart services to clear a stuck job?**
A: Not just for that. A restart could interrupt other jobs. Since 6.0.1, a scheduled task
cleans up jobs stuck for **more than 72 hours**.

## Backup and Recovery

**Q: How do I back up SnapCenter itself?**
A: Use the [repository steps](backup-restore.md#protect-the-snapcenter-repository). Don't
copy live database files.

**Q: Can I restore just one file?**
A: With the Windows file system plug-in, clone the backup and copy the file from the clone.
A restore would **overwrite the whole original location**. Other plug-ins work differently.

---

## See Also

- [NetApp SnapCenter Operations](index.md)
- [NetApp SnapCenter Troubleshooting](../../../../troubleshooting/index.md)
