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

### Retention Lock Review

![Retention Lock Review](../../../../../assets/data-domain-proc-retention-lock-review.svg)

```bash
# Check if retention lock is enabled on an MTree
mtree retention-lock status /data/col1/<mtree_name>

# List MTrees with retention lock enabled
mtree list --verbose | grep -E "mtree|retention"
```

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

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: NFS export already exists for /data/col1/<mtree>` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

Test the mount from the client:
```bash
mount -t nfs <dd-ip>:/data/col1/<mtree> /mnt/test
ls /mnt/test
```

## Configure CIFS Share

```bash
# Create a CIFS share pointing to the MTree
cifs share create <share-name> "<description>" /data/col1/<mtree>

# Enable the share
cifs share enable <share-name>

# Verify the share is listed
cifs share show
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Share '<share-name>' already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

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
