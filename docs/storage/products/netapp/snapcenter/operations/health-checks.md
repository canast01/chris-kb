---
tags:
  - netapp
  - operations
description: "How to check SnapCenter jobs, hosts, backups, secondary copies and repository backups."
---
# SnapCenter — Health Checks

<div class="kb-summary">
How to check SnapCenter jobs, hosts, backups, secondary copies and repository backups.

*Applies to: NetApp SnapCenter 6.2*
</div>
![Daily Checks](../../../../../assets/storage-netapp-snapcenter-hc-daily-checks.svg)

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

---

## Run This Routine

1. Run the [daily job check](../scripts/) for yesterday.
2. Compare each important resource's latest backup with its recovery goal. **A job count
   alone doesn't show that every resource was backed up.**
3. Check the hosts and the day's backups with the PowerShell commands below. Look into any
   host that isn't available.
4. If you use copies on secondary storage, run the ONTAP commands below. Compare the full
   list with your records, and follow the
   [SnapMirror checks](../../../snapmirror/operations/health-checks/).
5. Check that `Get-SmRepositoryBackups` lists a recent repository backup.
6. Check free disk space, certificates and alerts. NetApp says job logs are kept until you
   remove them, so watch how much space they use.

**SnapCenter (PowerShell):**

```powershell
# Enter your sign-in details when asked. Don't type a password in the command.
Open-SmConnection -SMSbaseUrl https://snapcenter.example.com:8146

Get-SmHost -IncludePluginInfo $true
Get-SmRepositoryBackups

# The backups from one finished day, including each job's status
Get-SmBackupReport -FromDateTime "11/28/2026 12:00 AM" -ToDateTime "11/29/2026 12:00 AM"
```

**Destination ONTAP cluster** (not PowerShell). These commands are read-only:

```bash
snapmirror show -fields state,status,healthy,unhealthy-reason,lag-time
snapmirror show -healthy false
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/snapmirror-show.html
```

`Get-SmJob` isn't in NetApp's command reference. If a check used it, that check **hasn't
shown** that your backups are OK. An empty result doesn't mean everything is healthy.

## Health Check

![Health Check](../../../../../assets/storage-netapp-snapcenter-hc-health-check.svg)

- [ ] Every important resource has a backup that's recent enough
- [ ] You've looked into every failed, unfinished or unknown job
- [ ] Secondary copies are recent, and their relationships are healthy
- [ ] You've tested restores for each important application

Sources: [`Get-SmHost`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Get-SmHost.html), [`Get-SmBackupReport`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Get-SmBackupReport.html) and [NetApp's monitoring guide](https://docs.netapp.com/us-en/snapcenter/admin/concept_monitor_jobs_schedules_events_and_logs.html)

---

## Verify

- You've looked into every problem and unknown result
- The people who need the alerts receive them

---

## See also

- [Snapcenter — Procedures](../procedures/)
- [Snapcenter — CLI Reference](../cli-reference/)
- [Snapcenter — Common Issues](../../troubleshooting/common-issues/)
