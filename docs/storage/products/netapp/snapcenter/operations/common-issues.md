---
tags:
  - netapp
  - operations
description: "How to check common SnapCenter problems without losing data."
---
# SnapCenter — Known Issues

<div class="kb-summary">
How to check common SnapCenter problems without losing data.

*Applies to: NetApp SnapCenter 6.2*
</div>
![SnapCenter — Known Issues](../../../../../assets/storage-netapp-snapcenter-operations-common-issues.svg)

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

---

## Incident Triage

Save the job details **before** you change or restart anything. If a restore is running,
tell its application owner.

```powershell
# Enter your sign-in details when asked. Don't type a password in the command.
Open-SmConnection -SMSbaseUrl https://snapcenter.example.com:8146
# Use the date of the problem, in the SnapCenter Server's time zone
Get-SmJobSummaryReport -Date "11/28/2026" | Format-List SmJobId, JobName, JobType, Status, JobError
Get-SmHost -IncludePluginInfo $true
```

## Common Issues Reference

| Symptom | Check first | What to do |
|---|---|---|
| A host isn't available | DNS, plug-in status, 8145 from the server to the host, and 8146 from the host to the server | Fix the cause. Don't remove the host to clear an error |
| A backup failed | Job details, application logs, plug-in rights and free space | Fix the cause, then run and check a new backup |
| A copy on secondary storage failed | The [SnapMirror checks](../../../snapmirror/operations/health-checks/) on the destination cluster | **Don't resync or initialize it just to clear the error.** Keep the snapshots and ask NetApp |
| A restore can't map a LUN | Which hosts and applications are using the LUN now | **Don't unmount or remap it if it might be in use.** Stop and ask the application owner and NetApp |
| SQL Server won't restore | Users, SQL Server Agent jobs, recovery path and transaction logs | Follow the [SQL Server steps](../backup-restore/#sql-server-database-restore). Don't change the database to `RESTORING` just to clear an error |
| A job looks stuck | Whether its details change, and whether other jobs are running | Don't restart services just for this. Save the logs and ask NetApp. Since 6.0.1, jobs stuck for more than 72 hours are cleaned up on a schedule |
| The web page isn't available | Server health, free space and recent changes | Save the logs **before** restarting anything. Plan any restart, because jobs may be running |

Source: [NetApp's monitoring guide](https://docs.netapp.com/us-en/snapcenter/admin/concept_monitor_jobs_schedules_events_and_logs.html)

---

## See also

- [SnapCenter — Backup & Restore](backup-restore.md)
- [SnapCenter — CLI Reference](cli-reference.md)
- [SnapCenter — Health Checks](health-checks.md)
- [NetApp SnapCenter — Operations](index.md)
- [SnapCenter — Architecture](../../architecture/)
- [SnapCenter — Initial Deployment](../../deploy/)
- [NetApp SnapCenter — Security](../../security/)
- [NetApp SnapCenter — Troubleshooting](../../troubleshooting/)
