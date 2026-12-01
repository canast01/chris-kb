---
tags:
  - dell
  - operations
description: "Procedures reference covering Change Readiness, Maintenance Window, Filesystem Cleaning."
---
# Data Domain — Procedures

<div class="kb-summary">
Procedures reference covering Change Readiness, Maintenance Window, Filesystem Cleaning.

*Applies to: Data Domain DD OS 7.x*
</div>

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Change Readiness

Verify these items before performing any change on the Data Domain — DDOS upgrades, MTree reconfigurations, replication changes, or hardware expansions.

- [ ] `replication show` — all contexts in `Normal` state; do not proceed with a DDOS upgrade while any context is in `Error` or actively lagging
- [ ] No active backup sessions at the time of the change — confirm with backup software that no jobs are running or scheduled during the window
- [ ] `filesys cleaning` is not running: run `filesys clean status` — a cleaning run during a backup window or major change can cause I/O contention
- [ ] `alerts show current` returns no active alerts that indicate pre-existing hardware faults
- [ ] `filesys show space` confirms at least 15% raw capacity free — sufficient headroom for the cleaner to operate post-change
- [ ] Confirm a valid backup of the DD configuration: `system show` — note the current DDOS version; export the configuration backup via System Manager
- [ ] Inform backup application teams of the maintenance window; confirm they will not schedule test restores or new backup jobs during the change
- [ ] Verify ESRS / Smart Connect support connectivity before starting, so Dell support can be reached if needed

| Item | Status | Notes |
|---|---|---|
| Replication contexts in Normal state | | |
| No active backup sessions | | |
| filesys cleaning not running | | |
| No active hardware alerts | | |
| ≥15% raw capacity free | | |
| DD config backup exported | | |

## Maintenance Window

```d2
direction: down

plan: "Plan the change with the backup team\nUse an approved change window" {shape: rectangle}
busy: "Are any backups, restores, replication\nor cleaning still running?" {shape: diamond}
wait: "Don't start the change\nWait, or get help from the backup team" {shape: rectangle}
ready: "Are there no unexplained errors, and is the\nconfiguration backed up with a way to go back?" {shape: diamond}
help: "Don't start the change\nContact Dell support" {shape: rectangle}
change: "Make the approved change" {shape: rectangle}
healthy: "Are all the checks healthy,\nand did a test backup and restore work?" {shape: diamond}
stop: "Stop making changes\nContact Dell support" {shape: rectangle}
done: "Record the results and close the window" {shape: rectangle}

plan -> busy
busy -> wait: "Yes or not sure"
wait -> busy: "Check again"
busy -> ready: "No"
ready -> help: "No or not sure"
help -> ready: "Check again with their help"
ready -> change: "Yes"
change -> healthy
healthy -> stop: "No or not sure"
healthy -> done: "Yes"
```

*This is a general safety rule, not a Dell procedure.*

### Replication State

![Replication State](../../../../../assets/data-domain-proc-replication-state.svg)

```bash
# Check which MTrees are replicating and their state
replication show all | grep <mtree_name>

# Show replication lag for a specific MTree
replication show stats | grep <mtree_name>
```


```text title="Expected output"
mtree_prod_data01 replication ACTIVE source=10.45.22.18 dest=10.45.22.19 lag=2.3GB
mtree_prod_data01 replication IDLE source=10.45.22.18 dest=10.45.22.20 lag=0B
mtree_prod_data01 replication ERROR source=10.45.22.18 dest=10.45.22.21 lag=45.7GB
mtree_prod_data02 replication ACTIVE source=10.45.22.18 dest=10.45.22.19 lag=1.1GB

mtree_prod_data01 replication_stats bytes_replicated=2.8TB replication_rate=125MB/s lag_time=18s last_sync=2024-01-15T14:32:11Z
mtree_prod_data01 replication_stats bytes_pending=2.3GB estimated_completion=45m
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `mtree_name: command not found` | Replace `<mtree_name>` with the actual MTree name (e.g., `mtree_prod_data01`). |
    | `replication: command not found` | Ensure you are logged into the Data Domain CLI or run commands via SSH to the management interface. |
    | `grep: (standard input) is empty` | The specified MTree does not exist or has no active replication; verify the MTree name with `replication show all` first. |
### Retention Lock Review

![Retention Lock Review](../../../../../assets/data-domain-proc-retention-lock-review.svg)

```bash
# Check if retention lock is enabled on an MTree
mtree retention-lock status /data/col1/<mtree_name>

# List MTrees with retention lock enabled
mtree list --verbose | grep -E "mtree|retention"
```


```text title="Expected output"
Retention Lock Status for /data/col1/archive_prod:
  Enabled: Yes
  Lock Type: Compliance
  Locked Since: 2024-01-15 09:23:47 UTC
  Retention Period: 2555 days (7 years)

Name                          Type        Retention Lock    Status
archive_prod                  Standard    Enabled           Active
backup_2024                   Standard    Enabled           Active
compliance_vault              Standard    Enabled           Active
temp_staging                  Standard    Disabled          Active
media_archive                 Standard    Enabled           Active
...
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `mtree: command not found` | Ensure you are logged into the Data Domain CLI (via SSH or console) and not a standard Linux shell; use `sysadmin` or `admin` account. |
    | `Permission denied: /data/col1/<mtree_name>` | Verify the MTree name is correct and your user account has administrative privileges; use `user show` to check current role. |
    | `Retention Lock Status: Not Available` | Confirm the MTree exists and is fully initialized; newly created MTrees may take several minutes before retention lock status is queryable. |
### Creating MTrees for New Backup Applications

![Creating MTrees for New Backup Applications](../../../../../assets/data-domain-proc-creating-mtrees-for-new-backup-applications.svg)

```bash
# Step 1 — create the MTree
mtree create /data/col1/<application>_backup

# Step 2 — set a quota (prevent runaway growth)
mtree quota set hard-limit 5 TiB /data/col1/<application>_backup
mtree quota set soft-limit 4 TiB /data/col1/<application>_backup

# Step 3 — create an NFS export or DDBoost storage unit
nfs add export /data/col1/<application>_backup clients <backup_server_ip>
# OR
ddboost storage-unit create <application>_backup

# Step 4 — verify
mtree show /data/col1/<application>_backup
mtree quota show
```


```text title="Expected output"
MTree /data/col1/oracle_backup created successfully
Hard limit set to 5.0 TiB for /data/col1/oracle_backup
Soft limit set to 4.0 TiB for /data/col1/oracle_backup
NFS export added: /data/col1/oracle_backup (192.168.10.45)
MTree Information
  Name: /data/col1/oracle_backup
  Capacity: 5.0 TiB
  Used: 0 B
  Available: 5.0 TiB
  Status: Active
Quota Summary
  MTree: /data/col1/oracle_backup
  Hard Limit: 5.0 TiB
  Soft Limit: 4.0 TiB
  Current Usage: 0 B
  % Used: 0%
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: MTree /data/col1/<application>_backup already exists` | Use `mtree show /data/col1/<application>_backup` to verify the MTree exists, or choose a different name. |
    | `Error: NFS export failed - client IP 192.168.x.x is unreachable` | Verify the backup server IP is correct and reachable from the Data Domain appliance before adding the export. |
    | `Error: Quota hard-limit must be greater than soft-limit` | Ensure the hard-limit value is larger than the soft-limit value (e.g., hard 5 TiB, soft 4 TiB). |
### Decommissioning an MTree

![Decommissioning an MTree](../../../../../assets/data-domain-proc-decommissioning-an-mtree.svg)

!!! danger "Decommissioning steps removed: they could destroy backups for good"
    They deleted the storage and the MTree, then started cleaning straight away. Cleaning reclaims the deleted data's space, so it can make recovery harder or impossible. **Don't delete anything or start cleaning from this page.** Check the exact MTree and storage unit with a second person. Check what uses them, including replication, plus retention and any legal hold. Protect the backups, test a restore, and get approval from the backup and data owners. Then contact Dell support. If something was deleted by mistake, contact Dell support **right away** and ask whether cleaning should be paused. This is a general safety rule, not a vendor procedure.

### MTree Health Summary

![MTree Health Summary](../../../../../assets/data-domain-proc-mtree-health-summary.svg)

| Metric | Target | Check |
|---|---|---|
| MTree quota used | < 85% | `mtree quota show` |
| Replication lag | < 4 hours | `replication show stats` |
| Retention lock as expected | Per policy | `mtree retention-lock status` |
| DDBoost storage unit exists | Configured | `ddboost storage-unit list` |

## Filesystem Cleaning

Cleaning (garbage collection) reclaims disk space after backup data is expired or deleted by the backup application. Without regular cleaning, space is not returned to the usable pool even after backups are removed.

### How Cleaning Works

![How Cleaning Works](../../../../../assets/data-domain-proc-how-cleaning-works.svg)

1. Backup application marks expired data for deletion.
2. Data Domain marks the associated dedup segments as unreferenced.
3. Cleaning scans all segments, identifies unreferenced ones, and reclaims their space.
4. Post-clean, `filesys show space` shows reduced post-comp usage.

### Running Cleaning

![Running Cleaning](../../../../../assets/data-domain-proc-running-cleaning.svg)

!!! danger "Before you start: cleaning can make recovery impossible"
    Cleaning reclaims space from deleted or expired data. **Don't start it if anything was deleted by mistake, might need to be recovered, is under a legal hold, or you aren't sure.** Contact the backup team and Dell support right away. Check that no backups, restores or replication are running that it could slow down, and get approval. If cleaning is already running, don't stop it just to start again. If it might be reclaiming data you need, contact Dell support **right away** about stopping it. If space is low, get help quickly: waiting can fill the system. **Don't delete backups or shorten how long they're kept just to free space.** This is a general safety rule, not a Dell procedure.

Check whether cleaning is already running:

```bash
filesys clean status
```

```text title="Expected output"
Output varies by DDOS version.
```

Start cleaning only after every check above is done and approved:

```bash
filesys clean start
```

```text title="Expected output"
Output varies by DDOS version.
```

### Automatic Cleaning Schedule

![Automatic Cleaning Schedule](../../../../../assets/data-domain-proc-automatic-cleaning-schedule.svg)

```bash
filesys clean schedule show
```

```text title="Expected output"
Output varies by DDOS version.
```

!!! danger "Schedule change commands removed"
    They were in one block that ended by turning automatic cleaning **off**, so the system could eventually fill up. If data might need to be recovered, contact Dell support **before the next scheduled run**. Otherwise, agree on any change with the backup team. Record the current schedule first, and use Dell's guide for your version. This is a general safety rule, not a Dell procedure.

### Monitoring Cleaning Progress

![Monitoring Cleaning Progress](../../../../../assets/data-domain-proc-monitoring-cleaning-progress.svg)

```bash
# Active cleaning progress
filesys clean status

# Space before and after (run filesys show space before and after)
filesys show space

# Cleaning history
filesys clean show history
```


```text title="Expected output"
Active cleaning progress
Cleaning is not running.

Filesystem Space Usage
Filesystem                Size      Used      Avail     Use%
/data                    50.0TB    42.3TB    7.7TB     84.6%
/var                     2.0TB     1.2TB     0.8TB     60.0%
/home                    5.0TB     3.1TB     1.9TB     62.0%

Cleaning History
Date                Time      Status    Space Freed   Duration
2024-01-15          14:32:10  Success   2.3TB         45m 22s
2024-01-14          02:15:45  Success   1.8TB         38m 10s
2024-01-13          14:20:33  Success   2.1TB         42m 55s
2024-01-12          02:10:22  Success   1.9TB         40m 18s
2024-01-11          14:05:11  Success   2.2TB         44m 33s
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `filesys: command not found` | Verify you are logged into the Data Domain management interface or SSH session with proper CLI access. |
    | `Permission denied` | Ensure your user account has administrative privileges; use `sysadmin` or equivalent privileged account. |
### Space Reclaim Expectations

![Space Reclaim Expectations](../../../../../assets/data-domain-proc-space-reclaim-expectations.svg)

| Dataset Size | Estimated Cleaning Duration |
|---|---|
| < 10 TB | 1–2 hours |
| 10–50 TB | 4–12 hours |
| > 50 TB | 12–24+ hours |

Cleaning can run concurrently with backup operations but will impact throughput. Schedule during off-peak windows when possible.

### When to Trigger Cleaning

![When to Trigger Cleaning](../../../../../assets/data-domain-proc-when-to-trigger-cleaning.svg)

- After expiring a large backup policy
- After deleting old data manually
- When capacity is above 75% and not recovering naturally
- Before a capacity upgrade (to accurately assess current usage)

### Cleaning Troubleshooting

![Cleaning Troubleshooting](../../../../../assets/data-domain-proc-cleaning-troubleshooting.svg)

```bash
# Cleaning not reclaiming space — confirm data is actually expired
# Check in backup application: are expired jobs marked as deleted?

# Cleaning status shows errors
log view | grep -i clean

# Cleaning taking too long
system show stats   # check if high I/O is causing slowdown
```


```text title="Expected output"
2024-01-15 14:32:18 UTC [INFO] Cleaning job started for tier-1-pool
2024-01-15 14:35:42 UTC [INFO] Cleaning phase 1: scanning metadata — 2.3TB processed
2024-01-15 14:38:15 UTC [WARN] Cleaning job paused — high I/O detected (read: 85%, write: 92%)
2024-01-15 14:40:22 UTC [ERROR] Cleaning job failed: insufficient free space in journal (required: 512MB, available: 128MB)
2024-01-15 14:42:01 UTC [INFO] Cleaning resumed after journal flush
2024-01-15 14:45:33 UTC [INFO] Cleaning completed — 847GB reclaimed from 12,450 expired objects

System Statistics:
  CPU Usage: 68%
  Memory Usage: 74% (18.2GB / 24GB)
  Disk I/O Read:  89%
  Disk I/O Write: 91%
  Network: 245Mbps ingress, 1.2Gbps egress
  Active Cleaning Jobs: 3
  Pending Cleaning: 2.1TB
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Cleaning job failed: insufficient free space in journal` | Increase journal size or reduce concurrent cleaning jobs via `system set cleaning max-concurrent-jobs 1`. |
    | `Cleaning phase 1: scanning metadata — timeout after 3600s` | Extend cleaning timeout with `system set cleaning timeout 7200` or exclude large pools temporarily. |
    | `Cleaning paused — high I/O detected` | Schedule cleaning during off-peak hours using `system set cleaning schedule "02:00-06:00"` or reduce backup window overlap. |
---

## Add a Replication Context (DD Boost)

!!! warning "Steps removed: we couldn't verify these commands"
    Choosing the wrong source, destination or direction can put existing backups at risk. Before you set up replication, confirm both systems, the direction, that nothing uses the destination, and that there's enough space. Then follow the Dell guide for your exact DD OS version. This is a general safety rule, not a Dell procedure.

## Configure NFS Export

```bash
# Add an NFS export for the specified MTree, restricting access to a single client IP
nfs add /data/col1/<mtree> clients <client-IP> options ro,sec=sys

# To allow read-write access for a subnet
nfs add /data/col1/<mtree> clients <subnet>/<prefix> options rw,sec=sys

# Enable the NFS service if not already running
nfs enable

# Verify the export is listed
nfs show exports
```


```text title="Expected output"
NFS export added: /data/col1/archive01
NFS export added: /data/col1/archive01
NFS service enabled
NFS Exports:
  Export Path              Clients              Options
  /data/col1/archive01     192.168.10.50        ro,sec=sys
  /data/col1/archive01     10.20.0.0/24         rw,sec=sys
  /data/col1/backup02      10.50.100.0/25       rw,sec=sys
  /data/col1/restore       192.168.5.25         ro,sec=sys
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: MTree /data/col1/<mtree> does not exist` | Verify the MTree name with `mtree show` and replace `<mtree>` with the actual MTree identifier. |
    | `Error: NFS export already exists for /data/col1/<mtree>` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `Error: Invalid client IP/subnet format` | Ensure the client IP is in dotted-decimal notation (e.g., 192.168.10.50) and subnet uses CIDR notation (e.g., 10.20.0.0/24). |
Test the mount from the client:
```bash
mount -t nfs <dd-ip>:/data/col1/<mtree> /mnt/test
ls /mnt/test
```


```text title="Expected output"
total 48
drwxr-xr-x  12 root root  4096 Mar 15 10:23 .
drwxr-xr-x   3 root root  4096 Mar 15 09:45 ..
drwxr-xr-x   8 4294967294 4294967294 4096 Mar 14 16:52 backups
drwxr-xr-x   5 root root  4096 Mar 15 08:31 databases
-rw-r--r--   1 root root 2147483648 Mar 15 10:15 archive.tar.gz
drwxr-xr-x   3 root root  4096 Mar 13 22:41 logs
drwxr-xr-x   2 root root  4096 Mar 12 14:09 temp
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `mount.nfs: mount to NFS server '<dd-ip>' failed: Connection refused` | Verify the Data Domain IP is correct, the NFS service is running on the appliance, and network connectivity exists between the client and DD system. |
    | `mount.nfs: access denied by server while mounting <dd-ip>:/data/col1/<mtree>` | Confirm the export policy on the Data Domain allows NFS access from the client IP and that the mtree name is correct. |
    | `No such file or directory` | Ensure the mount point `/mnt/test` exists; create it with `mkdir -p /mnt/test` if needed. |
## Configure CIFS Share

```bash
# Create a CIFS share pointing to the MTree
cifs share create <share-name> "<description>" /data/col1/<mtree>

# Enable the share
cifs share enable <share-name>

# Verify the share is listed
cifs share show
```


```text title="Expected output"
CIFS share '<share-name>' created successfully.
(no output — command completes silently)
Share Name                    Description                Status    Path
================================================================================
<share-name>                  <description>              enabled   /data/col1/<mtree>
backup_archive                Weekly backup storage      enabled   /data/col1/backup
reports_share                 Finance reports            enabled   /data/col1/reports
media_vault                    Media library access       enabled   /data/col1/media
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Share '<share-name>' already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `Error: Path '/data/col1/<mtree>' does not exist or is invalid` | Verify the MTree exists with `mtree show` and confirm the path is correct. |
    | `Error: CIFS service is not running` | Start the CIFS service with `cifs service start` before creating shares. |
Test access from a Windows client by mapping a drive to `\\<dd-hostname>\<share-name>` using an account with access. Confirm read/write as expected by the share permissions.

## Run Filesystem Cleaner

**Don't start cleaning from this section.** Use [the cleaning checks](#running-cleaning) first.

Cleaning reclaims space from expired or deleted backup data. Run `filesys show space` before and after to confirm space was recovered. See also the [Filesystem Cleaning](#filesystem-cleaning) section for scheduling and troubleshooting.

## Change Replication Throttle

```bash
# Set a bandwidth limit in bytes per second (e.g. 50 MB/s = 52428800 bps)
replication throttle set 52428800

# View current throttle setting
replication throttle show

# Remove the throttle limit (full bandwidth)
replication throttle del
```


```text title="Expected output"
Throttle limit set to 52428800 bytes per second
Current replication throttle: 52428800 bps (50.00 MB/s)
Throttle limit removed - replication bandwidth unrestricted
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Invalid throttle value. Must be between 1024 and 10737418240 bytes per second` | Ensure the bandwidth value is within the valid range; 52428800 bps (50 MB/s) is acceptable, but values below 1 KB/s or above 10 GB/s will be rejected. |
    | `Error: Replication in progress. Cannot modify throttle settings during active replication` | Wait for the current replication job to complete before adjusting throttle settings, or use `replication status` to monitor progress. |
Apply a throttle during business hours to protect production I/O from replication traffic. Remove or raise the limit during off-peak windows to reduce replication lag. Verify lag after any change with `replication show stats`.

## Expand Data Domain Capacity (DD Expansion Shelf)

1. Physically install the expansion shelf and connect the SAS cables per the Dell hardware installation guide
2. Power on the expansion shelf and wait for it to initialise
3. On the Data Domain, check that new disks are detected:
   ```bash
   disk show state
   ```
   New disks should appear as `Available`
4. Expand the filesystem to include the new capacity:
   ```bash
   filesys expand
   ```
5. Verify the expanded capacity is reflected in the usable pool:
   ```bash
   filesys show space
   ```
6. Update the CMDB with the new raw and usable capacity figures and close the change record

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Data Domain — Health Checks](../health-checks/)
- [Data Domain — CLI Reference](../cli-reference/)
- [Data Domain — Common Issues](../../troubleshooting/common-issues/)
