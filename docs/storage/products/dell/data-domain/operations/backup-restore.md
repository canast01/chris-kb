---
tags:
  - dell
  - operations
description: "Backup & Restore reference covering Overview, DDBoost Restore (Backup Application), NFS Direct Restore, CIFS/SMB Direct Restore, VTL Restore and 5 more..."
---
# Data Domain — Backup & Restore

<div class="kb-summary">
Backup & Restore reference covering Overview, DDBoost Restore (Backup Application), NFS Direct Restore, CIFS/SMB Direct Restore, VTL Restore and 5 more sections.

*Applies to: Data Domain DD OS 7.x*
</div>
![Data Domain — Backup & Restore](../../../../../assets/storage-dell-data-domain-operations-backup-restore.svg)

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Overview

![Overview](../../../../../assets/storage-dell-data-domain-operations-backup-restore-mermaid-svg.svg)

!!! danger "Don't restart cleaning just because a restore has finished"
    First, have the data owner check the restored data. Use [the cleaning checks](procedures.md#running-cleaning) first. If the file system is read-only, **don't make it writable to clear an error**. Find out why, and contact Dell support. This is a general safety rule, not a Dell procedure.

---

## DDBoost Restore (Backup Application)

DDBoost restores are initiated entirely from the backup application. The Data Domain's role is passive — it serves deduplicated data to the backup server, which rehydrates it on the fly.

```bash
# Monitor DD Boost connections during an active restore
ddboost show clients
ddboost show clients --verbose  # includes per-client read throughput

# Monitor read throughput from the DD side
ddboost show stats | grep -i read

# Check if multiple restore streams are active
ddboost show clients | grep -c connected
```

### Per-Application Restore Initiation

| Backup Software | Restore Entry Point | Notes |
|---|---|---|
| Veeam Backup & Replication | Veeam Console → Restore → Entire VM or Files | Instant VM Recovery reads directly from DD via DD Boost |
| NetBackup | bprestore CLI or NetBackup Administration Console | OST plugin routes reads through DD Boost storage unit |
| CommVault | CommCell Console → Restore → Browse and Restore | MediaAgent reads from DD via DD Boost; no DD CLI steps required |
| Avamar | Avamar Administrator → Restore | Avamar validates restore job against DD and restores deduped data |
| IBM Spectrum Protect (TSM) | TSM restore session via VTL or NFS | No DD Boost; data served via VTL emulation or NFS mount |

### Validate DDBoost Restore Throughput

During a restore, monitor that throughput is meeting expectations:

```bash
# DD-side read throughput
ddboost show stats

# System I/O load during restore
system show stats | grep -i throughput
```

If throughput is below expected, check for:
- Active cleaning cycle (`filesys clean status`)
- Disk errors (`disk show state`)
- Network saturation (`net show stats`)

---

## NFS Direct Restore

For backup software using NFS mounts, or for granular file recovery, mount the MTree directly on the target server.

### Mount the MTree

```bash
# On the Data Domain — confirm the NFS export exists
nfs show exports | grep /data/col1/<mtree-name>

# If the export does not exist, add it
nfs add export /data/col1/<mtree-name> clients <target-server-ip>

# On the target/restore server — mount the MTree
mount -t nfs <dd-hostname>:/data/col1/<mtree-name> /mnt/dd-restore

# Verify the mount is accessible
ls -la /mnt/dd-restore/
```

### Restore Files from NFS Mount

```bash
# Navigate to the backup data directory
ls /mnt/dd-restore/<backup-job-directory>/

# Restore a specific directory
cp -a /mnt/dd-restore/<backup-path>/ /target/restore/path/

# For large restores, use rsync for progress visibility and error handling
rsync -avP /mnt/dd-restore/<backup-path>/ /target/restore/path/

# After restore, unmount
umount /mnt/dd-restore
```

### NFS Restore — Common Issues

| Issue | Cause | Fix |
|---|---|---|
| Mount fails | Export does not exist or client IP not permitted | `nfs show exports`; add client IP to export |
| Permission denied | `root-squash` set; backup data owned by root | `nfs modify export /data/col1/<name> clients <ip> options rw,no-root-squash` |
| Slow NFS read speed | `sync` option set (safe but slower) | Use `async` option for restore; revert to `sync` after |
| Mount hangs | NFS service issue on DD | `nfs status`; check `alerts show current` |

---

## CIFS/SMB Direct Restore

For Windows-based restores without a DD Boost–capable backup application.

```bash
# On the Data Domain — confirm the CIFS share exists
cifs share show | grep <share-name>

# If the share does not exist, create it
cifs share add /data/col1/<mtree-name>

# On the Windows restore server — map the share
# net use Z: \\<dd-hostname>\<share-name> /user:<domain>\<username>

# Or access via UNC path in File Explorer:
# \\<dd-hostname>\<share-name>\
```

---

## VTL Restore

VTL (Virtual Tape Library) restores are managed entirely by the backup media server. The DD emulates a physical tape library with drives and slots.

```bash
# Verify VTL is operational
vtl status

# List available virtual slots and their contents
vtl show slots

# List virtual drives
vtl show drives

# If a tape is not visible to the backup software, confirm the slot is loaded
vtl show libraries
```

The backup media server must be FC-zoned to the DD VTL FC ports. Confirm zoning is correct if tapes are not visible to the backup application.

---

## Data Domain Configuration Backup and Recovery

### Configuration Backup

The DD configuration backup captures system settings, user accounts, network configuration, MTree definitions, replication context definitions, and DDOS licensing. It does **not** contain backup data — it only contains the DD system configuration.

```bash
# Create a manual configuration backup
config backup create

# List available configuration backups
config backup list

# Show configuration backup details
config backup show

# Export a configuration backup to a remote server
config backup export scp://user@<jump-host>:/path/backups/dd01-config-$(date +%Y%m%d).bak
```

**Best practice:** Create a configuration backup before every planned change. Export the configuration backup off-appliance to a management server so it is available even if the DD is unavailable.

### Configuration Restore

```bash
# Restore from a specific named backup
config backup restore <backup-name>

# List available backups if the name is unknown
config backup list
```

Configuration restore replaces the current DD configuration with the saved snapshot. It does not affect backup data in the DDFS.

---

## MTree Replication as a Restore Source (DR Scenario)

In a DR scenario where the primary DD is unavailable, backup data can be restored directly from the DR (destination) DD.

### Before a Failover or Failback

!!! danger "Failback can overwrite backups made after the failover"
    Once backups are written to the DR system, the original system no longer has the newest data. Replicating in the original direction can overwrite those newer backups. **Don't resync until they're protected and Dell Support has confirmed the direction.** Zero lag doesn't prove that the right copy was kept.

1. Contact your incident lead, backup team and Dell Support. Agree on who can approve the failover or failback.
2. Make sure the original system can't accept new backups while the DR system is in use.
3. List the backups that exist on only one system, and protect them before any replication change.
4. Follow the Dell and backup software guides for your exact versions. Plan how to undo each step.
5. Before relying on either copy, run a test restore. A successful sign-in or a connected client doesn't prove that the data can be restored.

*This is a general safety rule, not a Dell procedure. We don't have the Dell guide for this section yet, so follow the Dell guide for your exact DD OS version.*

---

## FastCopy — Efficient Intra-DD Data Movement

FastCopy performs efficient data movement within the same DD filesystem. Because it operates at the dedup segment level, it does not transfer duplicate data — it updates pointers. Useful for seeding a new MTree from an existing one, or creating a local copy for testing.

```bash
# Copy data from one MTree path to another (same DD)
fastcopy copy source /data/col1/<source-mtree>/<path> \
    destination /data/col1/<destination-mtree>/<path>

# Check FastCopy status
fastcopy status
```

FastCopy is not a substitute for replication — it creates a local copy on the same array, which does not protect against array-level failure.

---

## Performance Expectations

| Scenario | Expected Throughput | Notes |
|---|---|---|
| DDBoost restore (DSP enabled) | 200–500 MB/s per stream | DSP must be enabled on the backup client |
| DDBoost restore (multiple streams) | Scales to array limit (model-dependent) | DD9900: up to 68 TB/hr aggregate |
| NFS restore (10GbE) | 100–300 MB/s | Bound by network MTU and NFS block size |
| NFS restore (jumbo frames, 9000 MTU) | 200–500 MB/s | Requires jumbo frame support on all network devices |
| CIFS restore | 50–200 MB/s | SMB protocol overhead; lower than NFS |
| VTL restore (FC) | Up to 32 Gb/s FC link speed | Bound by FC zoning and drive count |

### Restore Performance Tuning

- Enable DD Boost DSP: `ddboost option set distributed-segment-processing enabled`
- Use multiple concurrent restore streams from the backup application
- Set NFS MTU to 9000 (jumbo frames) on both the DD and the backup server for NFS restores
- Check whether cleaning is running. If it might be reclaiming data you need, contact Dell support **right away**. Otherwise, ask the backup team before you stop it
- For very large restores, check that the LACP bond is active and both links are healthy: `net config bond show`

---

## Restore Validation Checklist

| Step | Action | Status |
|---|---|---|
| 1 | Confirm `filesys status` shows Enabled and Running | |
| 2 | Confirm no active hardware alerts (`alerts show current`) | |
| 3 | Confirm cleaning is stopped or not running (`filesys clean status`) | |
| 4 | Confirm NFS export or DDBoost storage unit is accessible | |
| 5 | Initiate restore from backup application | |
| 6 | Monitor DD throughput during restore (`ddboost show stats` or `ddboost show clients`) | |
| 7 | Confirm all restored files/VMs are accessible at the destination | |
| 8 | If cleaning was stopped, use [the cleaning checks](procedures.md#running-cleaning) before restarting it | |
| 9 | Document restore completion time and throughput for future SLA planning | |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Data Domain — Procedures](../procedures/)
- [Data Domain — Health Checks](../health-checks/)
- [Data Domain — Common Issues](../../troubleshooting/common-issues/)
