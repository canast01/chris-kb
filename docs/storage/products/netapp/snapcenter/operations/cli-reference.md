---
tags:
  - netapp
  - operations
description: "Common SnapCenter PowerShell commands, the risks of each one, and where to find the REST API."
---
# SnapCenter — CLI Reference

<div class="kb-summary">
Common SnapCenter PowerShell commands, the risks of each one, and where to find the REST API.

*Applies to: NetApp SnapCenter 6.2*
</div>
![SnapCenter — CLI Reference](../../../../../assets/storage-netapp-snapcenter-operations-cli-reference.svg)

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

---

## PowerShell Module

Check each command in NetApp's reference, or with `Get-Help`, before you use it. Having the
same name as a Microsoft command doesn't mean it works with SnapCenter.

| Command | Use |
|---|---|
| [`Open-SmConnection`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Open-SmConnection.html) | Sign in. The session lasts 24 hours. Close the window when you finish |
| [`Get-SmJobSummaryReport`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Get-SmJobSummaryReport.html) | Show one day's jobs, in the server's time zone |
| [`Get-SmBackupReport`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Get-SmBackupReport.html) | Show backup jobs between two times |
| [`Get-SmBackup`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Get-SmBackup.html) | List backups. Use `-Secondary` to show only secondary copies |
| [`Get-SmHost`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Get-SmHost.html) | Show host and plug-in details |
| [`Get-SmLogs`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Get-SmLogs.html) | Save logs to a ZIP file |
| [`Protect-SmRepository`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Protect-SmRepository.html) | Set up repository backups |
| [`New-SmServerBackup`](https://docs.netapp.com/us-en/snapcenter-cmdlets/New-SmServerBackup.html) | Start a backup of the server |
| [`Remove-SmBackup`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Remove-SmBackup.html) | **Delete backups.** See the [checks](../procedures/#delete-a-backup) first |

### Read-only examples

```powershell
# Enter your sign-in details when asked. Don't type a password in the command.
Open-SmConnection -SMSbaseUrl https://snapcenter.example.com:8146
Get-SmJobSummaryReport -Date "11/28/2026"
Get-SmBackupReport -FromDateTime "11/28/2026 12:00 AM" -ToDateTime "11/29/2026 12:00 AM" -Status failed
Get-SmHost -IncludePluginInfo $true
```

For restores and clones, use your plug-in's guide and the [restore steps](../backup-restore/).
Don't reuse the old examples, because their options didn't match NetApp's reference.

---

## REST API

Open your server's own API page at `https://<server>:8146/swagger/`. Use the paths shown
there, because they can change between versions. NetApp lists support for the SQL Server,
SAP HANA and Oracle plug-ins. The VMware plug-in has a separate API.

Keep certificate checks on. Load passwords and tokens from your vault, and don't type them
in commands or save them in logs. Source:
[REST API overview](https://docs.netapp.com/us-en/snapcenter/sc-automation/overview_rest_apis.html)

---

## Verify

- Check the result in **Monitor > Jobs**. Starting a job doesn't mean that it succeeded

---

## See also

- [Snapcenter — Procedures](../procedures/)
- [Snapcenter — Scripts](../scripts/)
- [Snapcenter — Health Checks](../health-checks/)
