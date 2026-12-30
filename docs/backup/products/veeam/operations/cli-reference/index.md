---
tags:
  - veeam
  - operations
description: "Veeam PowerShell 7 cmdlets and REST API calls for version 13: connect, jobs, sessions, restore points, repositories, analyzer, logs, validator."
---
# Veeam — CLI Reference

<div class="kb-summary">
PowerShell and REST API commands for version 13.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
p: "PowerShell 7:\nBackup Administrator"
r: "REST API:\nany role"
v: "Backup server,\nport 443"
p -> v
r -> v
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

The PowerShell examples come from Veeam's command pages. **They weren't run.**

## Before you begin

- **Access:** PowerShell needs the role **Backup Administrator** and an account **without MFA**. The REST API works with smaller roles
- **Changes:** only the sections that say so
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values

## Connect

```powershell
# PowerShell 7 (pwsh), on a computer with the Veeam console
Import-Module Veeam.Backup.PowerShell
$cred = Get-Credential
Connect-VBRServer -Server vbr.example.com -Credential $cred
Get-VBRBackupServerInfo        # name, build, patch level
Disconnect-VBRServer
```

- Don't use `-Password`. The password ends up in the command history
- Don't use `-ForceAcceptTlsCertificate`. It accepts a false server, too. Install the right certificate instead

## Look

| Command | Shows |
|---|---|
| `Get-VBRJob` | Backup, replication, and other jobs. **Not** backup copy jobs |
| `Get-VBRBackupCopyJob` | Backup copy jobs |
| `Get-VBRComputerBackupJob` | Agent jobs |
| `Get-VBRBackupSession` | Runs of backup, replication and copy jobs |
| `Get-VBRComputerBackupJobSession` | Runs of agent jobs |
| `Get-VBRTapeBackupSession` | Runs of tape jobs |
| `Get-VBRSureBackupSession` | Runs of SureBackup jobs |
| `Get-VBRUnstructuredBackupSession` | Runs of file share jobs |
| `Get-VBRBackupRepository` | Simple repositories only |
| `Get-VBRBackupRepository -ScaleOut` | Scale-out repositories |
| `Get-VBRObjectStorageRepository` | Object storage |
| `Get-VBRViProxy` | VMware proxies |

**A script with only `Get-VBRJob` and `Get-VBRBackupSession` misses half of the jobs.**

### Useful Questions

```powershell
# Runs with a warning or an error
Get-VBRBackupSession | Where-Object { $_.Result -in 'Warning', 'Failed' } |
    Sort-Object EndTimeUTC -Descending | Select-Object -First 20

# Which machines had a problem in one run?
Get-VBRBackupSession -Name "<job> (Incremental)" | Get-VBRTaskSession

# Newest restore point of one machine
$backup = Get-VBRBackup -Name "<job>"
Get-VBRRestorePoint -Backup $backup -Name "<vm>" |
    Sort-Object CreationTime -Descending | Select-Object -First 1
```

For agent jobs, `Get-VBRRestorePoint` needs a star after the name: `-Name "<name>*"`.

## Change Something

```powershell
Get-VBRJob -Name "<job>" | Start-VBRJob
Get-VBRJob -Name "<job>" | Start-VBRJob -RetryBackup
Get-VBRJob -Name "<job>" | Stop-VBRJob -Gracefully      # finishes the current machine
Get-VBRJob -Name "<job>" | Disable-VBRJob
Start-VBRConfigurationBackupJob                         # configuration backup now
```

**Always name the job.** `Get-VBRJob | Disable-VBRJob` turns off all of them.

To stop a backup copy job, use `Stop-VBRBackupCopyJob`.

## Security Check

```powershell
Start-VBRSecurityComplianceAnalyzer -Wait
Get-VBRSecurityComplianceAnalyzerResults
```

## Logs for Support

```powershell
$job = Get-VBRJob -Name "<job>"
Export-VBRLogs -Job $job -FolderPath "D:\logs" -From (Get-Date).AddDays(-3) -Compress -Wait
```

## Check Backup Files

On a Windows backup server, in the installation folder (`%ProgramFiles%\Veeam\Backup and Replication\Backup`):

```text
Veeam.Backup.Validator.exe /backup:"<job> - <vm>" /report:"D:\report.html" /format:html
```

It reads the whole backup, so it takes long. It proves that the file isn't damaged, **not** that the machine starts.

## REST API

The address is `https://<server>/api/v1/...`, port 443. Version 12 uses port 9419.

| Version of Veeam | Header `x-api-version` |
|---|---|
| 13.2 | `1.3-rev3` |
| 13.1 | `1.3-rev2` |
| 13.0.1 | `1.3-rev1` |
| 12.3.1 and later | `1.2-rev1` |

| Call | Shows | Smallest role |
|---|---|---|
| `GET /api/v1/jobs/states` | All jobs, with the last result | Backup Viewer |
| `GET /api/v1/sessions` | Runs | Backup Viewer |
| `GET /api/v1/backupInfrastructure/repositories/states` | Free space | Backup Viewer |
| `GET /api/v1/backupInfrastructure/proxies/states` | Proxies that are offline | Backup Viewer |
| `GET /api/v1/restorePoints?isCorruptedFilter=true` | Damaged restore points (13.2) | Backup Viewer |
| `GET /api/v1/malwareDetection/events` | Malware warnings | Backup Viewer |
| `POST /api/v1/jobs/{id}/start` | **Starts** a job | Backup Operator |
| `GET /api/v1/configBackup` | Settings of the configuration backup | Backup Administrator |

Lists come in pages of 200. **Read all pages**, or you'll miss jobs. The [scripts](../scripts/index.md) do that.

Full list: [REST API reference](https://helpcenter.veeam.com/references/vbr/13/rest/index.html).

## See also

- [Scripts](../scripts/index.md)
- [All cmdlets](https://helpcenter.veeam.com/docs/vbr/powershell/)
