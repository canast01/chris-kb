---
tags:
  - operations
  - veeam
description: "CLI Reference reference covering Backup Infrastructure Topology, Sessions & History, Restore Points, VM Restore, Infrastructure and 1 more sections."
---
# Veeam — CLI Reference

<div class="kb-summary">
CLI Reference reference covering Backup Infrastructure Topology, Sessions & History, Restore Points, VM Restore, Infrastructure and 1 more sections.

*Applies to: Veeam Backup & Replication v13 (13.1.2) · VBR 12.3 (legacy)*
</div>

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Timing:** safe to run during business hours unless a step is marked ⚠ (causes interruption)
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Backup Infrastructure Topology

The Veeam component hierarchy governs how jobs are routed, where data lands, and which components need to be healthy for a job to succeed.

![Backup Infrastructure Topology](../../../../../assets/backup-veeam-operations-cli-reference-mermaid-svg.svg)

---

## Veeam PowerShell module

v13 and v12 use the **Veeam.Backup.PowerShell** module, installed with the Veeam Backup & Replication Console (the old `VeeamPSSnapIn` snap-in is not used). Start a session from the console main menu (**Console > PowerShell**) or from Windows PowerShell, then connect:

```powershell
# Confirm the module is installed
Get-Module -Name Veeam.Backup.PowerShell -ListAvailable

# Connect to a local or remote backup server
Connect-VBRServer -Server "<vbr-server>" -Credential (Get-Credential)

# Backup server name, build and patch level
Get-VBRBackupServerInfo
```

Source: <https://helpcenter.veeam.com/docs/vbr/powershell/running_ps_sessions_windows.html>

---

## Restore Points

```powershell
# List restore points for a VM
Get-VBRRestorePoint -Name "vm01" | Select Name, CreationTime, IsCorrupted

# Find latest restore point for a VM
Get-VBRRestorePoint -Name "vm01" | Sort-Object CreationTime -Descending | Select -First 1

# Find restore points for all VMs in a job
Get-VBRBackup -Name "prod-vm-daily" | Get-VBRRestorePoint
```

---

## VM Restore

```powershell
$rp = Get-VBRRestorePoint -Name "vm01" | Sort-Object CreationTime -Descending | Select -First 1

# Instant VM Recovery to an ESXi host (-Server is mandatory)
$esxi = Get-VBRServer -Name "<esxi-host>"
Start-VBRInstantRecovery -RestorePoint $rp -Server $esxi -Reason "DR test"

# Full VM restore to the original location
Start-VBRRestoreVM -RestorePoint $rp -ToOriginalLocation -Reason "DR test"

# File-level restore (Windows)
Start-VBRWindowsFileRestore -RestorePoint $rp
```

---

## Infrastructure

```powershell
# List standalone repositories with cached free/total space
Get-VBRBackupRepository | Select Name,
  @{N="FreeTB"; E={[math]::Round($_.GetContainer().CachedFreeSpace/1TB,2)}},
  @{N="TotalTB"; E={[math]::Round($_.GetContainer().CachedTotalSpace/1TB,2)}}

# List scale-out backup repositories
Get-VBRBackupRepository -ScaleOut

# List VMware backup proxies
Get-VBRViProxy
```

---

## Configuration Backup

```powershell
# Run the configuration backup job now (no parameters; target and schedule
# come from the configuration backup job settings in the console)
Export-VBRConfiguration

# Show configuration backup job settings (Enabled, Repository, RestorePointsToKeep, ...)
Get-VBRConfigurationBackupJob
```

---

## Verify

- **Job status:** confirm backup job completed with status Success (not Warning)
- **Recovery test:** restore a single file or VM from the new backup to confirm restorability
- **Retention:** verify old recovery points are expiring per the configured retention policy

---

## See also

- [Veeam — Procedures](../procedures/)
- [Veeam — Scripts](../scripts/)
- [Veeam — Health Checks](../health-checks/)
