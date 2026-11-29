---
tags:
  - troubleshooting
  - veeam
search:
  boost: 1.5
description: "Veeam diagnostic commands: check job status and session history with PowerShell, identify proxy and repository issues, collect the support bundle, and..."
---
# Veeam — Diagnostics

<div class="kb-summary">
Veeam diagnostic commands: check job status and session history with PowerShell, identify proxy and repository issues, collect the support bundle, and gather log files for Veeam B&R and Veeam ONE cases.

*Applies to: Veeam Backup & Replication v13 (13.1.2) · VBR 12.3 (legacy)*
</div>

```d2
direction: right

A: "Veeam Issue" {shape: rectangle}
B: "Check Dashboard\nFailed jobs list" {shape: rectangle}
C: "C" {shape: rectangle}
D: "Get-VBRBackupSession\nLast 20 sessions" {shape: rectangle}
E: "Check infra health\nProxy / Repo status" {shape: rectangle}
F: "F" {shape: rectangle}
G: "Reset CBT\nVMware VADP API" {shape: rectangle}
H: "Test-NetConnection\nProxy port 6162" {shape: rectangle}
I: "Get-VBRBackupRepository\nCheck free space" {shape: rectangle}
J: "J" {shape: rectangle}
K: "Collect support bundle\nVBR Console → Help" {shape: rectangle}
L: "Open Veeam SR\nmy.veeam.com" {shape: rectangle}

A -> B
C -> D
C -> E
F -> G
F -> H
F -> I
J -> H
G -> K
H -> K
I -> K
K -> L
```

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
step_1_check_job_and_session_status: "Step 1 — Check job and session status" {shape: rectangle}
step_2_check_proxy_and_repository_he: "Step 2 — Check proxy and repository health" {shape: rectangle}
step_3_test_network_connectivity_to_: "Step 3 — Test network connectivity to proxies and\nrepositori" {shape: rectangle}
step_4_check_cbt_status_and_reset_if: "Step 4 — Check CBT status and reset if needed" {shape: rectangle}
step_5_collect_the_support_bundle: "Step 5 — Collect the support bundle" {shape: rectangle}
log_locations: "Log locations" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> step_1_check_job_and_session_status: investigate
symptom -> step_2_check_proxy_and_repository_he: investigate
symptom -> step_3_test_network_connectivity_to_: investigate
symptom -> step_4_check_cbt_status_and_reset_if: investigate
symptom -> step_5_collect_the_support_bundle: investigate
symptom -> log_locations: investigate
step_1_check_job_and_session_status -> resolution
step_2_check_proxy_and_repository_he -> resolution
step_3_test_network_connectivity_to_ -> resolution
step_4_check_cbt_status_and_reset_if -> resolution
step_5_collect_the_support_bundle -> resolution
log_locations -> resolution
```

## Before you begin

- **Access:** Veeam Backup & Replication console (local admin or Veeam Administrator role); PowerShell with the `Veeam.Backup.PowerShell` module (installed with the console; the old snap-in is not used)
- **Gather first:** the failing job name, last successful run time, and the exact error message from the job session log
- **Scope:** confirm whether the issue affects a single VM, a single job, all jobs on one proxy, or all jobs platform-wide
- **CBT caution:** resetting CBT forces a full VM scan on the next backup run — only do this for a single VM, not all VMs at once
- **Logging:** export the job session log from VBR console before contacting support — it contains the specific error code Veeam support needs

---

## Step 1 — Check job and session status

Run these commands in a Veeam PowerShell session (main menu **Console > PowerShell**, or `Connect-VBRServer` from Windows PowerShell):

```powershell
# Connect to the backup server (not needed when started from Console > PowerShell)
Connect-VBRServer -Server localhost

# List all jobs with last result and last run time
Get-VBRJob | Select-Object Name, JobType, LastResult,
  @{n='LastRun'; e={$_.LatestRunTime}} |
  Sort-Object LastRun -Descending | Format-Table -AutoSize
# Expected: LastResult = "Success" for all healthy jobs

# Recent backup sessions (last 20)
Get-VBRBackupSession | Sort-Object EndTime -Descending | Select-Object -First 20 |
  Select-Object JobName, Result, State, CreationTime, EndTime, Progress |
  Format-Table -AutoSize
# Result column: Success, Failed, Warning

# Task (per-VM) results for a job's sessions; session names are
# "<job-name> (Incremental)" / "(Full)" / "(Synthetic Full)"
Get-VBRBackupSession -Name "<job-name> (Incremental)" | Get-VBRTaskSession
```

---

## Step 2 — Check proxy and repository health

```powershell
# List all backup proxies and their current state
Get-VBRViProxy | Select-Object Name, Type,
  @{n='Host'; e={$_.Host.Name}},
  @{n='MaxTasks'; e={$_.Options.MaxTasksCount}} |
  Format-Table -AutoSize
# Type: HotAdd, SAN, NBD

# List all repositories with free space
Get-VBRBackupRepository | Select-Object Name, Type,
  @{n='FreeGB'; e={[math]::Round($_.GetContainer().CachedFreeSpace / 1GB, 1)}},
  @{n='TotalGB'; e={[math]::Round($_.GetContainer().CachedTotalSpace / 1GB, 1)}},
  @{n='AvailPct'; e={
    $t = $_.GetContainer().CachedTotalSpace
    if ($t -gt 0) { [math]::Round(($_.GetContainer().CachedFreeSpace / $t) * 100, 0) }
    else { 0 }
  }} | Format-Table -AutoSize
# Alert if AvailPct < 10%

# SOBR performance extents (if Scale-Out Backup Repository in use)
Get-VBRBackupRepository -ScaleOut | ForEach-Object {
  Get-VBRRepositoryExtent -Repository $_
}
```

---

## Step 3 — Test network connectivity to proxies and repositories

```powershell
# Test Veeam Data Mover port (6162) to each proxy
Get-VBRViProxy | ForEach-Object {
  $result = Test-NetConnection -ComputerName $_.Host.Name -Port 6162 -WarningAction SilentlyContinue
  [PSCustomObject]@{
    Proxy    = $_.Host.Name
    Port6162 = $result.TcpTestSucceeded
  }
} | Format-Table -AutoSize
# Expected: all TcpTestSucceeded = True

# Test Veeam Data Mover port to repository (2500–3300 is the failover range)
Test-NetConnection -ComputerName <repo-hostname> -Port 6162

# For SMB/CIFS repositories: also test port 445
Test-NetConnection -ComputerName <repo-hostname> -Port 445

# Check Veeam Transport service on a proxy or repo
# (Run on the proxy/repo Windows host)
Get-Service "VeeamTransportSvc" | Select-Object Name, Status, StartType
```

---

## Step 4 — Check CBT status and reset if needed

CBT (Changed Block Tracking) failures cause "Failed to read changed block tracking data" errors in backup jobs.

Reset CBT on the affected VM as described in Veeam KB1113, "How to reset vSphere Virtual Machine CBT": <https://www.veeam.com/kb1113>. Run an active full backup afterwards to establish a new CBT baseline.

**When to reset CBT:**
- Error: `"Failed to read CBT data"` or `"CBT is unsupported"`
- After a vSphere host crash or storage vMotion without snapshot removal
- After reverting a VM to snapshot outside of Veeam

---

## Step 5 — Collect the support bundle

```text
Method 1: VBR Console (recommended)
  1. Main menu → Help → Support Information (launches the Export Logs wizard)
  2. Scope: "Export logs for this job" (job issues) or
     "Export all logs for selected components" (restore / other issues)
  3. Date range: last N+1 days, where N = days since the issue occurred
  4. Location: default C:\temp\logs on the backup server
  5. Apply — when finished, "Open folder" shows the .zip for Veeam Support
  Sources: https://helpcenter.veeam.com/docs/vbr/userguide/launch_export_logs_wizard.html
           https://www.veeam.com/kb1832

Method 2: Manual log collection
  - Windows backup server / Windows proxies and repositories: %ProgramData%\Veeam\Backup
  - Linux backup server (Veeam Software Appliance): /var/log/VeeamBackup
    (clean 13.1 installs: /var/lib/veeam/VeeamBackupLogFolder for backup service logs)
  - Linux servers and ESXi hosts: /var/log/VeeamBackup or /tmp/VeeamBackup
  Source: https://helpcenter.veeam.com/docs/vbr/userguide/logging.html
```

---

## Log locations

| Component | Path | What to look for |
|---|---|---|
| Veeam Backup Service | `%ProgramData%\Veeam\Backup\Svc.VeeamBackup.log` ([KB1825](https://www.veeam.com/kb1825)) | Service-level errors |
| Jobs, components, services | `%ProgramData%\Veeam\Backup\` (separate folders per job) | Job errors, transport errors |
| PowerShell cmdlets | `%UserProfile%\AppData\Local\Veeam\Backup\VeeamPowerShell.log` | Cmdlet errors |
| Installation / upgrade | `%ProgramData%\Veeam\Setup\Temp` | Setup failures |
| Linux backup server | `/var/log/VeeamBackup` | Job and service logs (v13 appliance) |
| Windows Event log | Application log (Veeam providers) | Service crashes, disk errors |

```powershell
# Windows Event log for Veeam errors (last 24 hours)
Get-WinEvent -FilterHashtable @{ LogName = 'Application'; StartTime = (Get-Date).AddHours(-24) } |
  Where-Object { $_.ProviderName -like "Veeam*" -and $_.LevelDisplayName -in "Error","Warning" } |
  Select-Object TimeCreated, LevelDisplayName, Message | Format-List
```

---

## See also

- [Veeam — Common Issues](../common-issues/)
- [Veeam — Escalation](../escalation/)
- [Veeam — Health Checks](../../operations/health-checks/)

## Verify resolution

- `Get-VBRJob | Select Name, LastResult` shows `Success` for all affected jobs after next scheduled run
- `Get-VBRBackupRepository` shows free space above 10% for all repositories
- No `VeeamTransportSvc` errors in Windows Event log on proxies
- Run one manual active full backup on a previously failing VM to confirm CBT baseline is healthy
- Monitor for 2 job cycles before closing the incident
