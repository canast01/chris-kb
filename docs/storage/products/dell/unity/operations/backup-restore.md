---
tags:
  - dell
  - operations
description: "Backup & Restore reference covering Overview, Protection Method Selection, Native Snapshots, Snapshot Schedules, Veeam Backup & Replication Integration..."
---
# Unity — Backup & Restore

<div class="kb-summary">
Backup & Restore reference covering Overview, Protection Method Selection, Native Snapshots, Snapshot Schedules, Veeam Backup & Replication Integration and 6 more sections.

*Applies to: Unity XT*
</div>

!!! danger "Don't rely on the Unity commands on this page"
    Some of the commands use paths that **aren't in Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19, September 2026)**. Other versions weren't checked. Even when a path is in the guide, the options and sample output here may be wrong. If a health check or script ignores an error, a problem can look healthy. **Don't copy commands or scripts from this page.** Use Unisphere or Dell's guide for your version.

![Unity — Backup & Restore](../../../../../assets/storage-dell-unity-operations-backup-restore.svg)

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Overview

Dell Unity provides multiple data protection mechanisms that can be used independently or in combination. Match the protection method to the recovery objective:

| Method | RPO | RTO | Use Case |
|---|---|---|---|
| Native snapshots | Near-zero (last snapshot) | Minutes (attach and read) | Operational recovery — file deletion, LUN corruption |
| Replication (async) | Minutes to hours (configurable) | 30–60 minutes (failover) | Disaster recovery to secondary site |
| Replication (sync) | Zero (synchronous) | Minutes | DR for zero data loss requirements |
| Veeam Storage Snapshots | Last Veeam job run | Hours (restore from Veeam) | VM-level backup with Unity snapshot integration |
| NDMP backup | Last backup job | Hours (restore from tape/object) | NAS file system backup to external media |
| Clone (thin clone) | Point-in-time | Seconds (clone attach) | Dev/test environment refresh from production |

## Protection Method Selection

!!! warning "Diagram removed: don't use old copies"
    The diagram that was here had lost some of its labels or arrows, so it could be misleading. **Don't use saved or printed copies of it to plan or make changes.** Check the vendor's guide for your exact version instead.

## Native Snapshots

Unity snapshots are space-efficient redirect-on-write copies stored within the same storage pool as the source resource. They consume space only for changed blocks after the snapshot is taken.

### Snapshot Basics

```bash
# List all snapshots (all resources)
uemcli -d <ip> -u admin /prot/snap show

# List snapshots for a specific LUN
uemcli -d <ip> -u admin /prot/snap show -res <lun_id>

# List snapshots for a specific file system
uemcli -d <ip> -u admin /prot/snap show -res <fs_id>

# Detailed snapshot view — creation time, expiry, size, state
uemcli -d <ip> -u admin /prot/snap show -detail
```


```text title="Expected output"
You are not logged in
Please enter your password:
Snapshot ID: snap_123456789
Resource ID: sv_1
Resource Type: LUN
Creation Time: 2024-01-15 14:32:18
Expiry Time: 2024-02-15 14:32:18
Size: 107374182400
State: Ready

Snapshot ID: snap_987654321
Resource ID: sv_1
Resource Type: LUN
Creation Time: 2024-01-10 09:15:42
Expiry Time: 2024-02-10 09:15:42
Size: 53687091200
State: Ready

Snapshot ID: snap_456789012
Resource ID: fs_42
Resource Type: FileSystem
Creation Time: 2024-01-12 11:47:05
Expiry Time: 2024-01-19 11:47:05
Size: 21474836480
State: Ready
...
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid resource ID <lun_id>` | Verify the LUN ID exists using `uemcli -d <ip> -u admin /stor/lun show` and use the correct resource identifier format. |
    | `Error: Connection refused to <ip>:443` | Confirm the Unity array IP address is correct, reachable on the network, and the management interface is responding. |
    | `Error: Authentication failed for user admin` | Ensure the password is correct and the admin account has not been locked due to failed login attempts. |
### Creating Snapshots

```bash
# Create a LUN snapshot
uemcli -d <ip> -u admin /prot/snap create \
    -name prod-oracle-lun01.20260507 \
    -res <lun_id>

# Create a file system snapshot
uemcli -d <ip> -u admin /prot/snap create \
    -name fs-oracle-prod.20260507 \
    -res <fs_id>

# Create a snapshot with an expiry time (auto-delete after 7 days)
uemcli -d <ip> -u admin /prot/snap create \
    -name prod-oracle-lun01.20260507 \
    -res <lun_id> \
    -retentionDuration 7d

# Create a consistency group snapshot (multiple LUNs, crash-consistent)
uemcli -d <ip> -u admin /prot/snap create \
    -name cg-oracle-prod.20260507 \
    -res <consistency_group_id>
```


```text title="Expected output"
Create snapshot 'prod-oracle-lun01.20260507' for LUN 'lun_123456'? (yes/no): yes
Snapshot created successfully. ID: snap_987654321
Create snapshot 'fs-oracle-prod.20260507' for filesystem 'fs_789012'? (yes/no): yes
Snapshot created successfully. ID: snap_987654322
Create snapshot 'prod-oracle-lun01.20260507' with 7-day retention for LUN 'lun_123456'? (yes/no): yes
Snapshot created successfully. ID: snap_987654323
Retention policy set: auto-delete after 7 days
Create snapshot 'cg-oracle-prod.20260507' for consistency group 'cg_345678'? (yes/no): yes
Snapshot created successfully. ID: snap_987654324
Consistency group snapshot created (4 LUNs included, crash-consistent)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid resource ID <lun_id>` | Verify the LUN ID exists by running `uemcli -d <ip> -u admin /stor/lun list` and use the correct ID from the output. |
    | `Error: Authentication failed for user 'admin'` | Ensure the password is correct and the admin user has snapshot creation privileges; use `-p` flag to provide password interactively if needed. |
    | `Error: Snapshot name 'prod-oracle-lun01.20260507' already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
### Restoring from Snapshot

**LUN restore — full restore to point-in-time state:**


!!! danger "Snapshot restore, detach and delete commands removed"
    According to Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19, September 2026), a restore **replaces everything** in the storage resource. Unity automatically saves a snapshot of its current state first. `-backupName` only sets that snapshot's name. `-backupSnap` isn't a listed option, and there's no listed way to skip the snapshot. Don't delete snapshots or backups to make room for it. All hosts must finish reading and writing first. For a LUN, any attached snapshot must be detached and connected hosts disconnected, so plan this with their owners. Detaching a snapshot cuts off hosts that are using it. **A deleted snapshot can't be used for recovery.** Don't remove anything that depends on a snapshot, force a delete, or delete snapshots in bulk. Check the exact item with a second person and find out what uses it. Protect the data and test a restore, then get approval. Use Unisphere or Dell's guide for your version, or contact Dell support. The safety advice is general guidance, not a Dell procedure.

**LUN restore — attach snapshot for partial recovery:**


!!! danger "Snapshot restore, detach and delete commands removed"
    According to Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19, September 2026), a restore **replaces everything** in the storage resource. Unity automatically saves a snapshot of its current state first. `-backupName` only sets that snapshot's name. `-backupSnap` isn't a listed option, and there's no listed way to skip the snapshot. Don't delete snapshots or backups to make room for it. All hosts must finish reading and writing first. For a LUN, any attached snapshot must be detached and connected hosts disconnected, so plan this with their owners. Detaching a snapshot cuts off hosts that are using it. **A deleted snapshot can't be used for recovery.** Don't remove anything that depends on a snapshot, force a delete, or delete snapshots in bulk. Check the exact item with a second person and find out what uses it. Protect the data and test a restore, then get approval. Use Unisphere or Dell's guide for your version, or contact Dell support. The safety advice is general guidance, not a Dell procedure.

**File system snapshot — recover individual files:**

```bash
# Access snapshot content via the .ckpt directory on the NAS server
# On a Linux NFS client, the snapshot appears under:
ls /mnt/nfs-mount/.ckpt/<snapshot_name>/

# For SMB clients, access via Previous Versions (right-click > Restore previous versions)
# or browse to \\<nas-ip>\<share>\.snapshot\<snapshot_name>\
```


```text title="Expected output"
total 48
drwxr-xr-x  12 root root  4096 Nov 15 10:23 .
drwxr-xr-x   3 root root  4096 Nov 15 10:23 ..
-rw-r--r--   1 user1 group1 2048576 Nov 15 09:45 database_backup.sql
-rw-r--r--   1 user1 group1 1024000 Nov 15 09:47 config_archive.tar.gz
drwxr-xr-x   5 user1 group1  4096 Nov 15 09:50 application_data/
-rw-r--r--   1 user1 group1 512000 Nov 15 09:52 logs_2024-11-15.zip
drwxr-xr-x   3 user1 group1  4096 Nov 15 09:55 reports/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ls: cannot access '/mnt/nfs-mount/.ckpt/<snapshot_name>/': No such file or directory` | Verify the NFS mount point is active with `mount | grep nfs` and confirm the snapshot name is correct and exists on the Unity array. |
    | `Permission denied` | Ensure your user has read permissions on the snapshot directory; check with `getfacl /mnt/nfs-mount/.ckpt/<snapshot_name>/` and request access from the storage administrator if needed. |
**File system restore — full restore:**


!!! danger "Snapshot restore, detach and delete commands removed"
    According to Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19, September 2026), a restore **replaces everything** in the storage resource. Unity automatically saves a snapshot of its current state first. `-backupName` only sets that snapshot's name. `-backupSnap` isn't a listed option, and there's no listed way to skip the snapshot. Don't delete snapshots or backups to make room for it. All hosts must finish reading and writing first. For a LUN, any attached snapshot must be detached and connected hosts disconnected, so plan this with their owners. Detaching a snapshot cuts off hosts that are using it. **A deleted snapshot can't be used for recovery.** Don't remove anything that depends on a snapshot, force a delete, or delete snapshots in bulk. Check the exact item with a second person and find out what uses it. Protect the data and test a restore, then get approval. Use Unisphere or Dell's guide for your version, or contact Dell support. The safety advice is general guidance, not a Dell procedure.

### Deleting Snapshots


!!! danger "Snapshot restore, detach and delete commands removed"
    According to Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19, September 2026), a restore **replaces everything** in the storage resource. Unity automatically saves a snapshot of its current state first. `-backupName` only sets that snapshot's name. `-backupSnap` isn't a listed option, and there's no listed way to skip the snapshot. Don't delete snapshots or backups to make room for it. All hosts must finish reading and writing first. For a LUN, any attached snapshot must be detached and connected hosts disconnected, so plan this with their owners. Detaching a snapshot cuts off hosts that are using it. **A deleted snapshot can't be used for recovery.** Don't remove anything that depends on a snapshot, force a delete, or delete snapshots in bulk. Check the exact item with a second person and find out what uses it. Protect the data and test a restore, then get approval. Use Unisphere or Dell's guide for your version, or contact Dell support. The safety advice is general guidance, not a Dell procedure.

## Snapshot Schedules

Automate snapshot creation with schedules. Unity supports daily, weekly, and interval-based schedules with configurable retention.


!!! danger "Snapshot schedule commands removed"
    One block set up a schedule, then removed it from a LUN and tried to delete it. That could leave data without scheduled snapshots. If you used it, check every schedule in Unisphere. **Don't delete any snapshots.** Check the exact item with a second person and find out what uses it. Protect the data and test a restore, then get approval. Use Unisphere or Dell's guide for your version, or contact Dell support. The safety advice is general guidance, not a Dell procedure.

### Recommended Snapshot Schedule

| Protection Tier | Schedule | Retention | Use Case |
|---|---|---|---|
| Hourly | Every 1 hour | 24 copies (24 hours) | Active databases, high-churn workloads |
| Daily | 02:00 daily | 7 copies (1 week) | All production LUNs and file systems |
| Weekly | 00:00 Sunday | 4 copies (4 weeks) | Monthly point-in-time access for compliance |
| Monthly | 00:00 1st of month | 12 copies (1 year) | Long-term retention for regulated data |

Stack schedules on critical resources — assign both an hourly and a daily schedule to the same LUN or file system.

## Veeam Backup & Replication Integration

Veeam integrates with Unity via the Dell Unity Storage Plugin for Veeam. When configured, Veeam triggers Unity snapshots as part of its backup job, enabling:

```mermaid
sequenceDiagram
  participant VBR as "Veeam B&R Server"
  participant UNITY as "Unity REST API"
  participant VM as "VMware ESXi / VM"
  participant REPO as "Veeam Repo"
  VBR->>VM: quiesce / VSS snapshot
  VBR->>UNITY: POST /prot/snap (storage snapshot)
  UNITY-->>VBR: snapshot ID
  VBR->>UNITY: mount snapshot to proxy
  VBR->>REPO: transfer data from snapshot
  REPO-->>VBR: transfer complete
  VBR->>UNITY: DELETE snapshot
  note over VBR,UNITY: Snapshots accumulating = check<br/>Veeam job logs for delete errors
```

- Crash-consistent Unity-level snapshots for VMs on Unity-backed datastores.
- Near-instant VM restore from Unity snapshots without reading backup media.
- SureBackup verification using snapshot-mounted VMs.

### Requirements

- Veeam Backup & Replication Enterprise or Enterprise Plus license.
- Dell Unity Storage Plugin for Veeam (download from Dell support portal).
- Unity credentials with **Storage Administrator** role for Veeam's service account.
- Unity array reachable from the Veeam Backup Server on port 443 (HTTPS/REST API).

### Configuration Steps

1. Install the Dell Unity Storage Plugin on the Veeam Backup Server.
2. In Veeam: **Storage Infrastructure > Add Storage > Dell EMC > Unity**.
3. Enter the Unity management IP, credentials, and click **Connect**.
4. Veeam discovers Unity volumes and can now trigger snapshots during backup jobs.
5. In the Veeam backup job settings: **Storage > Guest processing > Application-aware processing** — enable for VSS-consistent snapshots of VMs.

### Verifying Veeam Snapshot Integration

After the first backup job:

```bash
# Confirm Veeam-triggered snapshots appear in Unity
uemcli -d <ip> -u admin /prot/snap show | grep -i veeam

# Check snapshot consumption — Veeam snapshots should be cleaned up after backup
uemcli -d <ip> -u admin /prot/snap show -detail | grep -E "Name|Size|State"
```


```text title="Expected output"
Name: veeam_backup_vm01_20240115_0200
Size: 47.5 GB
State: Ready

Name: veeam_backup_vm02_20240115_0200
Size: 52.3 GB
State: Ready

Name: veeam_backup_vm03_20240115_0145
Size: 38.9 GB
State: Ready

Name: veeam_backup_db_prod_20240114_2300
Size: 156.7 GB
State: Ready
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Authentication failed` | Verify the Unity array IP is reachable and credentials are correct with `uemcli -d <ip> -u admin /sys show`. |
    | `Command: show not found` | Ensure you are using the correct uemcli syntax; try `/prot/snap show` without additional flags first to confirm the command structure. |
    | `No snapshots found` | Confirm that Veeam backup jobs have completed and snapshots were created by checking Veeam job logs and Unity array event logs. |
Veeam should delete its Unity snapshots after transferring the data to the backup repository. If Veeam snapshots accumulate, investigate the Veeam job logs for errors during snapshot deletion.

## CommVault IntelliSnap Integration

CommVault integrates with Unity using the IntelliSnap module. Configure Unity as a snap array in CommVault:

1. In CommVault, navigate to **Storage Resources > Arrays > Add Array**.
2. Select **Dell EMC Unity** as the array type.
3. Enter the Unity management IP, credentials, and configure the snap engine.
4. Test the array connection.
5. Assign Unity snap policies to subclient configurations.

CommVault triggers Unity snapshots at backup time, mounts them to a proxy server for data transfer, and then deletes the snap after the backup completes. Retain at least one IntelliSnap per backup cycle in the Unity snap pool as a fast-recovery option.

## NDMP Backup (NAS File Systems)

Unity NAS servers support NDMP (Network Data Management Protocol) for direct backup of NAS file systems to tape or object storage media without routing data through an application server.


!!! danger "NDMP setup and removal commands removed"
    They were in one block, so pasting it all could stop NDMP backups. **Don't put passwords in commands.** Plan any change with the backup team, and make sure there's a tested backup. Use Unisphere or Dell's guide for your version. If you used a real password in the old command, or the sample password on a real system, change it and tell the security team. The safety advice is general guidance, not a Dell procedure.

Point the NDMP backup application to the NAS server IP and port 10000. Supported NDMP backup applications include Veritas NetBackup, IBM Tivoli Storage Manager, and Commvault (NDMP mode).

## Replication Failover and Failback Flow

```d2
direction: down

start: "A switch between sites is needed" {shape: rectangle}
guide: "Choose the approved guide for your\nreplication tool and exact version" {shape: rectangle}
protect: "Protect the data at both sites\nDon't delete snapshots or resync" {shape: rectangle}
off: "Is the copy you're leaving stopped, or fully\ncut off from users and storage?" {shape: diamond}
data: "Is the final copy confirmed, or has the data owner\naccepted in writing what will be lost?" {shape: diamond}
help: "Don't switch sites\nGet help from the incident lead and vendor" {shape: rectangle}
go: "Follow the approved guide\nHave the owners check the data" {shape: rectangle}
keep: "Don't resync until you know which data it will\nreplace, and the data owner has approved it" {shape: rectangle}

start -> guide -> protect -> off
off -> help: "No or not sure"
off -> data: "Yes"
data -> help: "No or not sure"
data -> go: "Yes"
help -> off: "Check again with their help"
go -> keep
```

*This is a general safety rule, not a Dell procedure.*

## Replication as DR Protection

Unity asynchronous replication provides RPO-based protection to a secondary Unity or PowerStore array. See the [CLI Reference — Replication](cli-reference.md#replication) section for full replication commands.


!!! danger "Replication commands removed: they could lose data or leave both copies in use"
    They put steps such as pause, sync, failover and failback together without safety checks between them. **Don't fail over, fail back, pause or sync from this page.** Make sure the copy you're leaving is stopped, or fully cut off from users and storage. Losing contact with it doesn't prove it's off. Check that the final copy succeeded, or get written approval for what will be lost. Protect both copies, then use Dell's replication steps for your version or contact Dell support. The safety advice is general guidance, not a Dell procedure.

For DR procedures including planned failover, failback, and reverse replication, see the [Procedures](procedures.md) page.

## Restore Validation

After any restore operation, run this validation sequence before declaring recovery complete:

### Post-Snapshot Restore Checklist

- [ ] System health in Unisphere loads and shows OK after the restore (a blank result isn't a pass)
- [ ] `uemcli /stor/config/pool show -detail` — pool capacity within acceptable range after restore; snapshot space has not caused pool to exceed 85% used
- [ ] LUN or file system is accessible from the target host (rescan SCSI bus on Linux, refresh disk on Windows)
- [ ] Application can read and write data from the restored volume — run application-level validation (database consistency check, application startup, file access test)
- [ ] Snapshot schedule remains active after restore — confirm the schedule still shows as assigned on the resource
- [ ] Document the restore: time, snapshot used, resource name, engineer, and application owner sign-off

### Backup Testing Schedule

| Activity | Frequency |
|---|---|
| Snapshot restore test (LUN) | Monthly — restore to a test host and validate data integrity |
| Snapshot restore test (NAS) | Monthly — restore a file system to a test NAS server and verify file access |
| Replication failover test | Quarterly — planned failover to DR site, confirm host connectivity, fail back |
| Veeam instant VM recovery test | Quarterly — power on a recovered VM from snapshot, confirm application starts |
| Full DR exercise | Annually — complete production-equivalent failover and failback with application owners |

Document all test outcomes including test date, resource tested, snapshot age, recovery time, and any issues encountered.

## Snapshot Capacity Management

Snapshots consume pool space for changed blocks. Uncontrolled snapshot growth can fill the pool and cause Unity to automatically invalidate older snapshots, which results in data loss.

```bash
# Show total snapshot space consumption per pool
uemcli -d <ip> -u admin /stor/config/pool show -detail | grep -E "Snap|Subscribed"

# Show space used by individual snapshots
uemcli -d <ip> -u admin /prot/snap show -detail | grep -E "Name|Size"

# Find the largest snapshots
uemcli -d <ip> -u admin /prot/snap show -detail | grep -E "Name|Size" | sort -k3 -rh | head -20
```


```text title="Expected output"
Pool Name: pool_sas_01
Snap Space Subscribed: 2.3 TB
Snap Space Used: 1.8 TB

Pool Name: pool_sas_02
Snap Space Subscribed: 5.7 TB
Snap Space Used: 4.2 TB

Name: backup_db_prod_20240115
Size: 847.5 GB

Name: backup_db_prod_20240114
Size: 623.2 GB

Name: backup_vm_cluster_20240115
Size: 512.8 GB

Name: backup_db_prod_20240113
Size: 489.1 GB

Name: archive_monthly_jan2024
Size: 356.4 GB
...
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `uemcli: command not found` | Install the Dell EMC CLI package or add its installation directory to your PATH environment variable. |
    | `Authentication failed for user 'admin'` | Verify the IP address is correct and the admin credentials are valid; use `-u <username> -p` to provide a password interactively if needed. |
    | `Connection timeout to <ip>:443` | Confirm the Unity array is reachable on the network and that port 443 is not blocked by a firewall. |
### Pool Capacity Alerts for Snapshots

| Pool Free Space | Action |
|---|---|
| > 25% | Healthy — snapshots accumulating normally |
| 15–25% | **Don't delete LUNs, data or snapshots just to free space.** Find out what's using it, and plan more space. Get help from the storage team and Dell support. If the pool is almost full, say it's urgent. |
| 10–15% | **Don't delete LUNs, data or snapshots just to free space.** Find out what's using it, and plan more space. Get help from the storage team and Dell support. If the pool is almost full, say it's urgent. |
| < 10% | Contact the storage team and Dell support **straight away**. Ask if any snapshots could be deleted automatically, and protect the ones you need. Don't delete LUNs, data or snapshots just to free space. |
| < 5% | Unity may invalidate snapshots and replication sessions to protect primary I/O — data loss risk |

Set capacity alerts in Unisphere at 70% and 80% consumed to get early warning before snapshot auto-deletion begins.

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Unity — Procedures](../procedures/)
- [Unity — Health Checks](../health-checks/)
- [Unity — Common Issues](../../troubleshooting/common-issues/)
