---
tags:
  - veeam
  - powershell
  - backup
  - cli-reference
description: "Veeam Backup & Replication PowerShell commands to connect, look at jobs and results, start jobs, find restore points and handle Instant Recovery."
---
# Veeam PowerShell Cheat Sheet

<div class="kb-summary">
The Veeam PowerShell commands for daily work: connect, look at jobs, find failures, start a job and check restore points. Each one is in the Veeam 13.2 command list.

*Applies to: Veeam Backup & Replication 13.x*
</div>

## Connect

| Command | What it does |
|---|---|
| `Connect-VBRServer -Server vbr01.example.com -Credential (Get-Credential)` | Signs in to a backup server |
| `Get-VBRServerSession` | Shows which server you're connected to |
| `Disconnect-VBRServer` | Signs out |

Don't use `-ForceAcceptTlsCertificate`. It accepts a certificate without a check.

## Look

| Command | What it shows |
|---|---|
| `Get-VBRJob` | Backup, replication and copy jobs |
| `Get-VBRJob -Name "Daily Backup"` | One job |
| `Get-VBRComputerBackupJob` | Veeam Agent jobs for physical servers |
| `Get-VBRBackupCopyJob` | Backup copy jobs |
| `Get-VBRTapeJob` | Tape jobs |
| `Get-VBRTapeMedium` | Tapes |
| `Get-VBRBackupRepository` | Where backups are stored |
| `Get-VBRBackup` | Backups on the repositories |
| `Get-VBRRestorePoint -Name "vm01"` | Restore points of one VM |

## Find What Failed

```powershell
# Sessions of the last 24 hours that didn't end well
$since = (Get-Date).AddHours(-24)
$bad = Get-VBRBackupSession | Where-Object { $_.CreationTime -ge $since -and "$($_.Result)" -ne 'Success' }
$bad | Sort-Object CreationTime | Format-Table JobName, State, Result, CreationTime

# Which VMs in those sessions?
$bad | ForEach-Object { Get-VBRTaskSession -Session $_ } | Format-Table Name, Status
```

A job that is still running has no result yet, so it's in the list too. An empty list can also mean that **no job ran**. Compare it with the jobs that you expect.

Agent jobs have their own command: `Get-VBRComputerBackupJobSession`.

## Start and Stop

| Command | What it does |
|---|---|
| `Start-VBRJob -Job (Get-VBRJob -Name "Daily Backup")` | Starts a job now. Add `-RunAsync` to get the prompt back at once |
| `Start-VBRJob -Job (Get-VBRJob -Name "Daily Backup") -RetryBackup` | Tries the failed VMs again |
| `Start-VBRComputerBackupJob -Job (Get-VBRComputerBackupJob -Name "Servers")` | Starts an agent job |
| `Sync-VBRBackupCopyJob -Job (Get-VBRBackupCopyJob -Name "Offsite") -ImmediateCopyLastRestorePoint` | Starts a backup copy job |
| `Stop-VBRJob -Job (Get-VBRJob -Name "Daily Backup")` | Stops a running job |

## Restore

| Command | What it does |
|---|---|
| `Get-VBRInstantRecovery` | Shows the Instant Recoveries that are running |
| `Stop-VBRInstantRecovery -InstantRecovery $ir` | Ends one. **Changes in the recovered VM are lost** if you didn't migrate it |
| `Get-VBRRestoreSession` | Shows past restores |

There's no copy-and-paste line for a full restore here, because it can overwrite the live VM. Follow [Veeam: standard procedures](../../backup/products/veeam/operations/procedures/index.md).

## See also

- [Veeam: health checks](../../backup/products/veeam/operations/health-checks/index.md)
- [Veeam: common issues](../../backup/products/veeam/troubleshooting/common-issues/index.md)
- [All commands (Veeam)](https://helpcenter.veeam.com/docs/vbr/powershell/cmdlets.html)
