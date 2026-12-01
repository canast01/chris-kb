---
tags:
  - operations
  - veeam
description: "The primary review surface is the Home view in the VBR console, which shows job counts grouped by status (Running, Success, Warning, Failed). Work through..."
---
# Veeam — Health Checks

<div class="kb-summary">
The primary review surface is the **Home** view in the VBR console, which shows job counts grouped by status (Running, Success, Warning, Failed). Work through this list top-to-bottom every morning.

*Applies to: Veeam Backup & Replication v13 (13.1.2) · VBR 12.3 (legacy)*
</div>

```d2
direction: right

begin_checks: "Begin Checks" {shape: oval}
surebackup_verification_sequence: "SureBackup Verification Sequence" {shape: rectangle}
run_this_routine: "Run This Routine" {shape: rectangle}
weekly_checks: "Weekly Checks" {shape: rectangle}
verify: "Verify" {shape: rectangle}
generate_report: "Generate Report" {shape: oval}

begin_checks -> surebackup_verification_sequence
surebackup_verification_sequence -> run_this_routine
run_this_routine -> weekly_checks
weekly_checks -> verify
verify -> generate_report
```

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## SureBackup Verification Sequence

SureBackup starts VMs in an isolated virtual lab and runs application-level tests — it is the only way to confirm a backup is truly restorable.

```mermaid
sequenceDiagram
    participant VBR as VBR Server
    participant VLab as Virtual Lab
    participant IsolatedProxy as Isolated Proxy VM
    participant RecoveredVM as Recovered VM (from backup)
    participant TestScript as Test Script / Heartbeat

    VBR->>VLab: Start SureBackup job
    VLab->>VLab: Publish isolated network (bubble)
    VBR->>IsolatedProxy: Mount backup restore point as NFS
    IsolatedProxy->>RecoveredVM: Power on VM in isolated lab
    RecoveredVM-->>IsolatedProxy: VM heartbeat received
    IsolatedProxy->>RecoveredVM: Run ping test
    IsolatedProxy->>RecoveredVM: Run application test script\n(SQL port check / Exchange health)
    RecoveredVM-->>IsolatedProxy: Test results returned
    IsolatedProxy-->>VBR: Report: Pass / Fail per VM
    VBR->>RecoveredVM: Power off test VM
    VBR->>VLab: Tear down virtual lab
    VBR-->>VBR: Record verification result in job session
    note over VBR: Failure = backup not confirmed restorable\nEscalate immediately
```

## Run This Routine

Run these commands on the VBR server each morning for a complete health snapshot.

1. **VBR service status** — confirm the core service is running:
   ```powershell
   Get-Service -Name VeeamBackupSvc | Select Status,DisplayName
   ```
2. **Backup job status (last 24 h)** — check every scheduled job's last result:
   ```powershell
   Get-VBRJob | Where {$_.IsScheduleEnabled} | Select Name,@{n='LastResult';e={$_.GetLastResult()}}
   ```
3. **Repository free space** — flag any repo below 10 % free:
   ```powershell
   Get-VBRBackupRepository | Select Name,@{n='FreeGB';e={[math]::Round($_.GetContainer().CachedFreeSpace/1GB,1)}}
   ```
4. **Failed backup sessions** — list all failures in the last 24 h:
   ```powershell
   Get-VBRBackupSession | Where {$_.Result -eq 'Failed' -and $_.CreationTime -gt (Get-Date).AddHours(-24)} | Select JobName,CreationTime,Result
   ```
5. **Proxy inventory** — list all VMware backup proxies (check state in **Backup Infrastructure > Backup Proxies**):
   ```powershell
   Get-VBRViProxy | Select Name,Host
   ```
6. **Tape library health** (if applicable) — confirm all drives are online:
   ```powershell
   Get-VBRTapeLibrary | Select Name,State,@{n='Drives';e={$_.Drives.Count}}
   ```
7. **Veeam ONE alarms** (if deployed) — review active alarms in the Veeam ONE client (Veeam ONE is monitored from its own console, not from VBR PowerShell).
8. **License expiry** — verify the licence is valid and not near expiry:
   ```powershell
   Get-VBRInstalledLicense | Select Edition,ExpirationDate,Status
   ```
9. **Replica health** (if replication jobs exist) — check last result for every replica job:
   ```powershell
   # Replication jobs follow the <env>-<workload>-repl naming standard
   Get-VBRJob -Name "*-repl" | Select Name,@{n='LastResult';e={$_.GetLastResult()}}
   ```
10. **Configuration backup** — confirm the configuration backup job is enabled and targets a repository:
    ```powershell
    Get-VBRConfigurationBackupJob | Select Enabled,Repository,RestorePointsToKeep
    ```

Flag any extent below 10% free space for immediate action (offload trigger or capacity expansion).

### Tape Check (if applicable)

- Confirm the daily tape job completed and media was ejected on schedule.
- Verify the **Tape** node shows no **Error** state for the library or drives.
- Confirm physical tapes are noted for offsite transport per the media rotation policy.

### Daily Checklist Summary

- [ ] Home view — review Success / Warning / Failed job counts
- [ ] Investigate all Failed jobs — document error and remediation
- [ ] Review all Warning jobs — identify root cause, escalate if recurring
- [ ] SOBR extents — confirm no Sealed or Unavailable extent
- [ ] Repository free space — flag any extent below 10% free
- [ ] Active sessions — confirm no job is running more than 2x its normal duration
- [ ] Tape eject — confirm tapes are offsite (if applicable)

---

## Weekly Checks

### SureBackup Verification Job Review

Run or review the scheduled SureBackup job for critical VM groups. In **Home > Last 24 Hours** (adjust filter to last 7 days), locate SureBackup sessions and check the **Verification** column.

A SureBackup failure means the backup is not confirmed restorable — escalate immediately.

```powershell
# List SureBackup sessions (Get-VBRBackupSession does not return SureBackup sessions)
Get-VBRSureBackupSession
```

### Repository Capacity Trend

Pull weekly capacity snapshots and compare against the previous week to identify jobs with abnormal data growth.

```powershell
# Capacity across all standalone repositories
Get-VBRBackupRepository | Select-Object Name,
    @{N="FreeGB";E={[math]::Round($_.GetContainer().CachedFreeSpace/1GB,1)}},
    @{N="TotalGB";E={[math]::Round($_.GetContainer().CachedTotalSpace/1GB,1)}}
```

Flag any repository trending to reach capacity within 30 days at current growth rate.

### Retention Compliance

Verify that restore point counts match the configured retention for each job.

```powershell
# Count restore points per backup job
Get-VBRBackup | ForEach-Object {
    $rp = Get-VBRRestorePoint -Backup $_
    [PSCustomObject]@{
        Job        = $_.JobName
        Points     = $rp.Count
        Oldest     = ($rp | Sort-Object CreationTime | Select-Object -First 1).CreationTime
        Newest     = ($rp | Sort-Object CreationTime -Descending | Select-Object -First 1).CreationTime
    }
}
```

---

## Verify

- **Job status:** confirm backup job completed with status Success (not Warning)
- **Recovery test:** test a restore on a separate, isolated system that can't reach live systems. Never restore over the original as a test. This is a general safety rule
- **Retention:** verify old recovery points are expiring per the configured retention policy

---

## See also

- [Veeam — Procedures](../procedures/)
- [Veeam — CLI Reference](../cli-reference/)
- [Veeam — Common Issues](../../troubleshooting/common-issues/)
