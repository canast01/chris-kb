---
tags:
  - pure-storage
  - flasharray
  - veeam
  - pure-protection
  - safemode
  - backup
  - ransomware-protection
  - snapshots
  - runbook
description: "Cross-product runbook integrating Pure Storage FlashArray, Veeam Backup and Replication, and Pure Protection with SafeMode immutable snapshots. Covers..."
---

# Pure Storage FlashArray with Veeam and Pure Protection

*Applies to: Storage (multi-vendor)*

<div class="kb-summary">
Cross-product runbook integrating Pure Storage FlashArray, Veeam Backup and Replication, and Pure Protection with SafeMode immutable snapshots. Covers FlashArray volume and protection group prep, Veeam storage snapshot integration, SafeMode immutability verification, and restore testing across crash-consistent and app-consistent scenarios.
</div>

![Pure Storage FlashArray with Veeam and Pure Protection — Diagram](../../assets/storage-runbooks-flasharray-veeam-pure-protection-diagram.svg)

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "Responder" as A
participant "Runbooks System" as B
participant "Dependent System" as C

A -> B: Architecture Overview
B --> A: OK
A -> B: Phase 1 FlashArray Preparation
B --> A: OK
A -> B: Phase 2 Veeam Integration
B --> A: OK
A -> B: Phase 3 SafeMode Verification
B --> A: OK
A -> B: Phase 4 Restore Testing
B --> A: OK
A -> B: Rollback
B --> A: OK

@enduml
```

## Before You Begin

**Prerequisites:**

| Component | Requirement |
|---|---|
| FlashArray | Purity 6.1+; admin credentials; SafeMode must be requested via Pure Support |
| Veeam B&R | v12+; Windows Server 2019+ or VBR appliance; connected to vCenter |
| Pure Storage Plugin for Veeam | Installed on Veeam server (download from Pure1/support portal) |
| Pure1 | Array registered in Pure1 (for SafeMode status view) |
| Network | Veeam server has iSCSI/FC access to FlashArray management and data ports |
| SafeMode | Must be enabled by Pure Support — submit SR before this runbook |

**Accounts needed:**

```text
pureuser (FlashArray) — array admin role
veeam_svc@corp.local  — Veeam service account, local admin on Veeam server
vcenter_backup@corp.local — vCenter read/backup role for Veeam
```

---

## Architecture Overview

![Pure Storage FlashArray with Veeam and Pure Protection — Diagram](../../assets/storage-runbooks-flasharray-veeam-pure-protection-d2.svg)

---

## Phase 1: FlashArray Preparation

### 1.1 Create Volumes and Host Group

```bash
# Connect to FlashArray CLI
ssh pureuser@flasharray01.corp.local

# Create volumes (one per VM datastore or per application)
purevol create --size 2T vol_vmdata01
purevol create --size 2T vol_vmdata02
purevol create --size 500G vol_veeam_proxy

# Create host entries for ESXi hosts
purehost create --iqn iqn.1998-01.com.vmware:esxi01 esxi01
purehost create --iqn iqn.1998-01.com.vmware:esxi02 esxi02

# Group ESXi hosts
purehgroup create --hostlist esxi01,esxi02 hg-esxi-cluster

# Connect volumes to host group
purevol connect --hgroup hg-esxi-cluster vol_vmdata01
purevol connect --hgroup hg-esxi-cluster vol_vmdata02

# Verify
purevol list --connection
```

### 1.2 Create Pure Protection Group

```bash
# Create protection group for production VMs
pureprotection create --vollist vol_vmdata01,vol_vmdata02 pg_prod

# Set snapshot schedule:
# Hourly snapshots retained for 24 hours
# Daily snapshots retained for 30 days
pureprotection set \
  --snap-frequency 3600 \
  --snap-retention 86400 \
  pg_prod

# Set daily schedule (runs at midnight)
pureprotection set \
  --replfreq 86400 \
  --repl-retention 2592000 \
  pg_prod

# Enable the schedule
pureprotection enable pg_prod

# Verify schedule
pureprotection list --schedule pg_prod
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Protection group 'pg_prod' already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

### 1.3 Enable SafeMode on Protection Group

```bash
# NOTE: SafeMode must first be activated on the array by Pure Support
# Once enabled, set eradication delay (minimum 24h, default 24h)

pureprotection safemode --enable --eradication-delay 1440 pg_prod
# eradication-delay is in minutes: 1440 = 24h

# Verify SafeMode status
pureprotection list pg_prod
# Look for: safemode = enabled, eradication_delay = 1440

# Take an immediate snapshot to verify SafeMode applies
pureprotection snap --suffix manual-test pg_prod

# List snapshots
pureprotection list --snap pg_prod
```

### 1.4 Verify Initial Snapshot

!!! danger "Permanent deletion command removed"
    **Eradicated Pure data can't be recovered from the array.** Don't do this to prepare for
    an upgrade or free space. Check the exact item, its owner, legal holds, replicas and
    SafeMode. Make sure there's a tested backup, and get approval. If you need space, contact
    Pure Support before you delete anything.

---

## Phase 2: Veeam Integration

### 2.1 Add FlashArray as Storage System in Veeam

1. Open **Veeam Backup and Replication Console**
2. Navigate to **Storage Infrastructure → Add Storage → Pure Storage → FlashArray**
3. Enter:
   - **Management IP/FQDN:** `flasharray01.corp.local`
   - **Credentials:** `pureuser` / `<password>`
4. Click **Next** → Veeam discovers volumes and protection groups
5. On **Storage Access** page — select iSCSI or Fibre Channel paths
6. Click **Finish**

### 2.2 Configure Backup Job with Storage Snapshot Integration

1. Navigate to **Home → Backup Job → Virtual Machine**
2. **Name:** `PROD-VMs-FlashArray`
3. **Virtual Machines:** Add VM folder or individual VMs on FlashArray-backed datastores
4. **Storage:** Backup repository (local repo or Scale-Out Backup Repository)
5. **Advanced settings → Integration tab:**
   - Enable: **Use storage snapshots to provide application consistency**
   - Provider: `Pure Storage FlashArray`
   - Select protection group: `pg_prod`
6. **Schedule:** Daily at 22:00, keep 14 restore points
7. Click **Finish**

### 2.3 Veeam PowerShell — Verify Job Configuration

```powershell
# On Veeam server
Add-PSSnapin VeeamPSSnapIn -ErrorAction SilentlyContinue

# Get job details
$job = Get-VBRJob -Name "PROD-VMs-FlashArray"
$job | Select-Object Name, JobType, ScheduleOptions

# Check storage integration is enabled
$job.GetStorageIntegrationOptions()

# Trigger an immediate backup run
Start-VBRJob -Job $job

# Monitor job progress
Get-VBRBackupSession | Where-Object {$_.JobName -eq "PROD-VMs-FlashArray"} | 
  Select-Object JobName, State, Progress, EndTime | Format-Table
```

### 2.4 Configure Backup Copy to Object Storage

The commands that were here used cmdlet names and options that aren't in Veeam's PowerShell reference, and they put the S3 secret key in the command. **Use the Veeam console, or the cmdlets that Veeam documents:**

1. `Add-VBRAmazonAccount` to save the S3 access key and secret key. Don't type the secret key into a saved script.
2. `Connect-VBRAmazonS3CompatibleService` to connect to the S3 service.
3. `Add-VBRAmazonS3CompatibleRepository` with `-EnableBackupImmutability` and `-ImmutabilityPeriod` to add the immutable repository. Veeam advises not setting immutability longer than the backup job's retention.
4. Create the backup copy job to that repository, and check its restore points and retention with the backup team.

Check every parameter in the [Veeam PowerShell reference](https://helpcenter.veeam.com/docs/vbr/powershell/add-vbramazons3compatiblerepository.html) for your Veeam version.

---

## Phase 3: SafeMode Verification

### 3.1 Verify Immutability from CLI

```bash
# Connect to FlashArray
ssh pureuser@flasharray01.corp.local

# List current SafeMode snapshots
pureprotection list --snap pg_prod | head -20

# Attempt to manually delete a SafeMode-protected snapshot
pureprotection delete --name "pg_prod.3600"
# Expected output:
# Error: Snapshot pg_prod.3600 cannot be eradicated — SafeMode lock active
# Remaining lock time: 23h 45m
```

### 3.2 Verify SafeMode Status in Pure1

1. Log into **Pure1:** `https://pure1.purestorage.com`
2. Navigate to your array → **Protection → Protection Groups**
3. Select `pg_prod` → verify **SafeMode: Enabled**
4. Check **Eradication Delay:** 1440 minutes
5. Review snapshot count and oldest/newest timestamps

### 3.3 Deletion Test (Controlled)

!!! danger "Permanent deletion command removed"
    **Eradicated Pure data can't be recovered from the array.** Don't do this to prepare for
    an upgrade or free space. Check the exact item, its owner, legal holds, replicas and
    SafeMode. Make sure there's a tested backup, and get approval. If you need space, contact
    Pure Support before you delete anything.

---

## Phase 4: Restore Testing

### 4.1 Veeam Instant VM Recovery from FlashArray Snapshot

```powershell
# On Veeam server — restore VM from latest FlashArray-integrated backup
$restorePoint = Get-VBRRestorePoint -Name "webvm01" | 
  Sort-Object CreationTime -Descending | Select-Object -First 1

# Start Instant VM Recovery (VM runs directly from backup storage)
$session = Start-VBRRestoreSession `
  -RestorePoint $restorePoint `
  -Reason "DR Test - Phase 4 Restore Validation"

# Get the recovered VM details
Get-VBRInstantRecoveryMount | Format-List VMName, DatastoreName, MountedAt
```

### 4.2 Granular Item Recovery (File-Level)

```powershell
# Mount backup for file-level restore
$restorePoint = Get-VBRRestorePoint -Name "fileserver01" | 
  Sort-Object CreationTime -Descending | Select-Object -First 1

# Start file-level restore session
Start-VBRWindowsFileRestore -RestorePoint $restorePoint

# For Linux guests:
Start-VBRLinuxFileRestore -RestorePoint $restorePoint
```

### 4.3 FlashArray Volume Restore from Pure Protection Snapshot

```bash
# SSH to FlashArray
ssh pureuser@flasharray01.corp.local

# List available snapshots
pureprotection list --snap pg_prod

# Copy volume from snapshot to a restore target volume
purevol copy pg_prod.86400.vol_vmdata01 vol_vmdata01_restore

# Connect restore volume to a test host
purevol connect --host esxi-test vol_vmdata01_restore

# On ESXi host — rescan and mount the restored datastore
# Then power on the VM from restored volume to validate data
esxcli storage core adapter rescan --all
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Volume vol_vmdata01_restore already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

### 4.4 RPO/RTO Summary

| Scenario | RPO | RTO | Method |
|---|---|---|---|
| Pure Protection snapshot (crash-consistent) | 1h | < 5 min | `purevol copy` from snapshot |
| Pure Protection snapshot (app-consistent with Veeam) | 1h | < 5 min | Veeam + FlashArray snap integration |
| Veeam Instant VM Recovery | Hours (last backup) | < 2 min | Instant recovery from repo |
| Veeam full VM restore | Hours (last backup) | 15–45 min | Full restore to datastore |
| Object storage backup copy | 24h | 1–4h | Restore from S3 immutable repo |
| SafeMode snapshot (post-ransomware) | Varies | < 30 min | `purevol copy` after lock expires |

---

## Rollback

If Veeam integration with FlashArray storage snapshots causes backup failures:

### Disable Storage Snapshot Integration

```powershell
# Revert to standard VADP backup (no FlashArray integration)
$job = Get-VBRJob -Name "PROD-VMs-FlashArray"
$options = $job.GetStorageIntegrationOptions()
$options.UseStorageSnapshots = $false
$job.SetStorageIntegrationOptions($options)
$job.SaveOptions()
```

### Disconnect FlashArray from Veeam (Emergency)

1. Open Veeam Console → **Storage Infrastructure**
2. Right-click `flasharray01.corp.local` → **Remove**
3. Existing restore points remain valid — jobs revert to VADP mode

### Revert to Previous Protection Group Schedule


!!! danger "Commands that turned off protection removed"
    The old block turned off protection for `pg_prod`, changed its schedule, then turned it back on. **If a later step failed, scheduled snapshots or replication could stay off.** **If someone used it, check the schedule, new snapshots and replication with the storage and backup teams straight away.** Don't change it again until Pure support says it's safe. **Keep the existing snapshots.** Check Veeam backups too, and test a restore in a safe, separate place. Keep the logs. If data was lost or people have lost access, treat it as an emergency. This is general safety guidance. It wasn't checked against a Pure guide.

**To go back to an earlier schedule:**

1. Find the approved settings. Check recovery needs and running jobs with the storage, backup and app teams.
2. Ask Pure support for a safe plan that **doesn't leave data unprotected**. Get approval.
3. Make one change at a time. Check that a new snapshot works, replication is up to date and a test restore succeeds.
4. If anything fails, **keep every snapshot** and contact Pure support.

---

## See Also

- [Storage Runbooks Index](../)
- [Veeam + ONTAP SnapVault Integration](../veeam-ontap-snapvault-integration/)
- [DR Failover: SRM + SnapMirror](../dr-failover-vmware-srm-snapmirror/)
- [Pure Storage FlashArray](../../products/pure/flasharray/)
- [Veeam Backup and Replication](../../../backup/products/veeam/)
