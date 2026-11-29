---
tags:
  - netapp
  - troubleshooting
search:
  boost: 1.5
description: "How to collect SnapCenter job, host and log details without changing anything."
---
# SnapCenter — Diagnostics

<div class="kb-summary">
How to collect SnapCenter job, host and log details without changing anything.

*Applies to: NetApp SnapCenter 6.2*
</div>
![SnapCenter — Diagnostics](../../../../../assets/storage-netapp-snapcenter-troubleshooting-diagnostics.svg)

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

These steps collect information without fixing anything. **Don't restart services, delete
jobs or remove hosts** until you've saved the details.

---

## Step 1 — Check jobs and hosts

```powershell
# Enter your sign-in details when asked. Don't type a password in the command.
Open-SmConnection -SMSbaseUrl https://snapcenter.example.com:8146
# Use the date of the problem, in the SnapCenter Server's time zone
Get-SmJobSummaryReport -Date "11/28/2026" | Format-List SmJobId, JobName, JobType, Status, JobError
Get-SmHost -IncludePluginInfo $true
```

If nothing is listed, that doesn't prove that everything is healthy. Check the date, and
whether your account can see every job.

## Step 2 — Save the logs

Use a new, private folder. Logs can contain host names and other private details:

```powershell
Get-SmLogs -JobId <job-id> -Path C:\PrivateLogs\job.zip
Get-SmLogs -ServerLogs -Path C:\PrivateLogs\server.zip
```

You can also open **Monitor > Jobs**, select the job, and choose **Download logs**. Get the
logs this way, because folders can be different in each version and installation.

## Step 3 — Check the network

Use the [ports page](../../architecture/ports/). Run this on the **SnapCenter Server**:

```powershell
Test-NetConnection -ComputerName <plug-in-host> -Port 8145
Test-NetConnection -ComputerName <ontap-management-address> -Port 443
```

On a **Windows plug-in host**, check the connection back to the server:

```powershell
Test-NetConnection -ComputerName <snapcenter-server> -Port 8146
```

These are the default ports, so use your own if you changed them. An open port doesn't prove
that sign-in or certificates work. **Keep certificate checks on.**

## Step 4 — Check storage

For copies on secondary storage, use the
[SnapMirror checks](../../../snapmirror/operations/health-checks/) on the destination
cluster. If you changed a storage password, update it in **Storage Systems** too.

Sources: [`Get-SmLogs`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Get-SmLogs.html), [NetApp's monitoring guide](https://docs.netapp.com/us-en/snapcenter/admin/concept_monitor_jobs_schedules_events_and_logs.html) and [NetApp's requirements](https://docs.netapp.com/us-en/snapcenter/install/requirements-to-install-snapcenter-server.html)

---

## Verify resolution

- A scheduled backup has succeeded, as well as one you started by hand
- You've checked the latest backup for each affected resource

---

## See also

- [SnapCenter — Common Issues](../common-issues/)
- [SnapCenter — Escalation](../escalation/)
- [SnapCenter — Health Checks](../../operations/health-checks/)
