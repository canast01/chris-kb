---
tags:
  - ceph
  - operations
description: "Ceph backup: RBD snapshot export for VM disks, CephFS snapshots for file data, RGW bucket replication for objects, cluster configuration backup, and MON..."
---
# Ceph — Backup & Restore

<div class="kb-summary">
Ceph backup: RBD snapshot export for VM disks, CephFS snapshots for file data, RGW bucket replication for objects, cluster configuration backup, and MON data recovery.

*Applies to: Ceph Reef / Squid*
</div>

```d2
direction: right

CLUSTER: "CLUSTER" {shape: rectangle}
RBD: "RBD Snapshots · VM / block volumes" {shape: rectangle}
CFS: "CephFS Snapshots · file data" {shape: rectangle}
RGW: "RGW Bucket Replication · object data cross-cluster" {shape: rectangle}
CFG: "cephadm config export · cluster configuration" {shape: rectangle}
RBDR: "Restore: rbd import to a NEW image" {shape: rectangle}
CFSR: "Restore: cp from .snap/ · snapshot subtree" {shape: rectangle}
RGWR: "Restore: sync pull · or re-enable zone" {shape: rectangle}
CFGR: "Settings: compare first, change only what you need" {shape: rectangle}

CLUSTER -> RBD
CLUSTER -> CFS
CLUSTER -> RGW
CLUSTER -> CFG
RBD -> RBDR
CFS -> CFSR
RGW -> RGWR
CFG -> CFGR
```

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

participant "Source\n(Ceph)" as SRC
participant "Backup Engine" as ENG
participant "Target / Vault" as TGT

SRC -> ENG: RBD Snapshot and Export
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: CephFS Snapshots
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: RGW Bucket Replication (Cross-Cluster DR)
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: RBD Mirroring (DR / Async Replication)
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Cluster Configuration Backup
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Restore from Configuration Backup
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done

@enduml
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## RBD Snapshot and Export

```bash
# Create snapshot before a change or on schedule
rbd snap create <pool>/<image>@backup-$(date +%F)
rbd snap ls <pool>/<image>

# Full export to file (for off-cluster backup)
rbd export <pool>/<image>@backup-$(date +%F) /mnt/backup/image-$(date +%F).img

# Incremental export (differential since last snapshot — much smaller)
rbd export-diff --from-snap <prev-snap> <pool>/<image>@<snap> /mnt/backup/diff.img

# Restore: import as new image
rbd import /mnt/backup/image.img <pool>/<new-image>

# A rollback OVERWRITES the image. Restoring to a NEW image is safer. If you must roll
# back, stop every client first: Ceph might not stop you if the image is in use.

# Apply incremental diff to existing image
rbd import-diff /mnt/backup/diff.img <pool>/<image>
```


```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/rbd/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `rbd: error: image rbd/vm-disk@backup-2025-01-15 is not protected` | Add `rbd snap protect <pool>/<image>@<snap>` before export-diff to prevent snapshot deletion during incremental operations. |
    | `rbd: error: failed to open /mnt/backup/image.img: No such file or directory` | Verify the backup file path exists and the mount point is accessible with `ls -lh /mnt/backup/`. |
    | `rbd: error: image rbd/new-image already exists` | Use a new image name. **Don't delete the existing one to make room.** |
## CephFS Snapshots

```bash
# Create snapshot — snapshots live in the .snap/ virtual directory of each CephFS directory
mkdir /mnt/cephfs/.snap/daily-$(date +%F)

# List existing snapshots
ls /mnt/cephfs/.snap/

# Restore: copy files out of the snapshot subtree
cp -a /mnt/cephfs/.snap/daily-2026-06-01/important-dir /mnt/cephfs/restored/

# Delete old snapshot
rmdir /mnt/cephfs/.snap/daily-2026-05-01

# Snapshot scheduling via CephFS snapshot scheduler module
ceph mgr module enable snap_schedule
ceph fs snap-schedule add / 1d               # daily snapshots at root
ceph fs snap-schedule retention add / 7d    # keep 7 days
ceph fs snap-schedule list /
```


```text title="Expected output"
(no output — command completes silently)
daily-2026-06-01
daily-2026-06-02
daily-2026-06-03
daily-2026-05-15
daily-2026-05-01
(no output — command completes silently)
(no output — command completes silently)
SCHEDULE_PATH  SCHEDULE  RETENTION
/              1d        7d
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `mkdir: cannot create directory '/mnt/cephfs/.snap/daily-2026-06-01': File exists` | Use a unique snapshot name or delete the existing snapshot with `rmdir /mnt/cephfs/.snap/daily-2026-06-01` first. |
    | `Error EPERM: permission denied` | Ensure the user running the command has write permissions on the CephFS mount and that snapshots are enabled with `ceph fs set <fs_name> allow_new_snaps true`. |
    | `Error: snap_schedule module is not available` | Enable the snap_schedule manager module with `ceph mgr module enable snap_schedule` before scheduling snapshots. |
## RGW Bucket Replication (Cross-Cluster DR)

```bash
# Check multi-site sync status on source
radosgw-admin sync status

# Commit any pending period updates
radosgw-admin period update --commit

# Bucket-level replication using S3 API (via AWS CLI pointed at RGW)
aws s3api put-bucket-replication \
    --bucket <src-bucket> \
    --replication-configuration file://replicate.json

# Check per-bucket sync status
radosgw-admin bucket sync status --bucket=<name>

# Force sync of a specific bucket
radosgw-admin bucket sync run --bucket=<name>
```


```text title="Expected output"
realm: default
zonegroup: us-west
zone: us-west-1a
metadata syncing: true
data syncing: true
full sync: false
incremental sync: true
sync-from-zone: (none)
source zone syncing: 0 shards, 0 entries
destination zone syncing: 0 shards, 0 entries

2024-07-15T09:42:18Z 7f8c2a1b9e4d: update period for realm=default, period=8f3c-9a2b-4e1d-7c5a

{
    "ReplicationConfiguration": {
        "Role": "arn:aws:iam::123456789012:role/ceph-replication",
        "Rules": [
            {
                "ID": "replicate-all",
                "Status": "Enabled",
                "Priority": 1,
                "Destination": {
                    "Bucket": "arn:aws:s3:::dest-bucket",
                    "ReplicationTime": {
                        "Status": "Enabled",
                        "Time": {
                            "Minutes": 15
                        }
                    }
                }
            }
        ]
    }
}

bucket sync status for 'prod-data':
    full sync: false
    incremental sync: true
    encrypted: false
    syncing shards: 8/8
    recovered shards: 8/8
    metadata syncing: true
    data syncing: true
    last sync marker: 2024-07-15T09:41:52Z

bucket sync run for 'prod-data': OK
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: bucket 'prod-data' not found` | Verify the bucket exists on the source zone with `radosgw-admin bucket list` and use the correct bucket name. |
    | `error: invalid replication configuration: missing Role ARN` | Ensure the replicate.json file contains a valid IAM role ARN in the Role field. |
    | `error: period update failed: another update in progress` | Wait for the previous period update to complete or check `radosgw-admin period get` to see the current state. |
## RBD Mirroring (DR / Async Replication)

```bash
# Enable mirroring on pool (image mode = per-image opt-in)
rbd mirror pool enable rbd image
# Pool mode (all images in pool are mirrored)
rbd mirror pool enable rbd pool

# Enable on specific image (journaling feature required)
rbd mirror image enable rbd/my-volume journaling

# On secondary cluster: import bootstrap token
rbd mirror pool peer bootstrap import rbd bootstrap-token

# Check mirror status
rbd mirror pool status rbd
rbd mirror image status rbd/my-volume

# Planned failover: stop all clients, then demote the image on the PRIMARY site first.
#   rbd mirror image demote rbd/my-volume       # on the primary site
# Check that the DR site has caught up, THEN promote it there:
#   rbd mirror image promote rbd/my-volume      # on the DR site
# If the primary site is down, make sure it can't be used before forcing a promotion.
# Forcing it causes split-brain. A resync replaces the out-of-date copy, so choose carefully.
```


```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/rbd/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `rbd: error: image rbd/my-volume does not have journaling feature enabled` | Enable journaling on the image with `rbd feature enable rbd/my-volume journaling` before enabling mirroring. |
    | `rbd: error: peer rbd-cluster-dr does not exist` | Bootstrap import the peer first using `rbd mirror pool peer bootstrap import rbd <bootstrap-token>` on the secondary cluster. |
    | `rbd: error: image rbd/my-volume is not mirrored` | Enable mirroring on the image or pool with `rbd mirror pool enable rbd image` or `rbd mirror image enable rbd/my-volume journaling`. |
## Cluster Configuration Backup

!!! danger "These files contain secrets"
    They can include **admin keys, disk encryption passphrases and cephadm's SSH key**.
    Encrypt them, limit who can read them, and store them away from the cluster.
    **They don't contain your data**, and they can't rebuild the cluster on their own.

```bash
#!/bin/bash
# ceph-config-export.sh DIR - save a copy of the cluster's settings for reference
# Each run makes a new folder. Exit codes: 0 = OK, 3 = failed. Alert on 3.
umask 077
fail() { echo "FAILED: $1" >&2; exit 3; }
[[ -d "$1" ]] || fail "usage: $0 EXISTING_FOLDER"
DIR=$(mktemp -d "$1/ceph-$(date +%F).XXXXXX") || fail "couldn't create a folder"

save() {
    local file="$DIR/$1"; shift
    "$@" > "$file" || fail "$* (don't use $DIR)"
    [[ -s "$file" ]] || fail "$* gave no output (don't use $DIR)"
}
save config.json      ceph config dump --format json
save config-key.json  ceph config-key dump
save auth.keyring     ceph auth export
save osd.json         ceph osd dump --format json
save specs.yaml       ceph orch ls --export
ceph osd getcrushmap -o "$DIR/crush.bin" || fail "couldn't save the CRUSH map (don't use $DIR)"
[[ -s "$DIR/crush.bin" ]] || fail "the CRUSH map is empty (don't use $DIR)"
echo "Saved: $DIR"
```

```text title="Example output (test data)"
Saved: /secure/ceph-2026-11-29.Ab12Cd
```

## Restore from Configuration Backup

!!! danger "Don't load old settings into a working cluster"
    An old CRUSH map can **move a lot of data or make it unavailable**. Old login keys can
    replace current ones or bring back deleted accounts. Compare the differences first,
    and change only what you need.

- **A lost or damaged RBD image:** restore it to a **new** image, then check it before anything uses it.
- **A lost cluster:** settings files can't bring your data back. **Keep all of the OSD disks and monitor data unchanged**, don't create a new cluster on those hosts, and get expert help. If the data can't be recovered, restore it from backups to a new cluster.

Running `ceph pg repair` isn't a way to recover a cluster. See [Troubleshooting PGs](https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-pg/).

---

## MON Data Recovery (Loss of Quorum)

!!! danger "Keep every monitor's data"
    If most monitors are down, normal `ceph` commands won't work. **Don't delete or rebuild
    a monitor.** Back up each monitor's data first, and get expert help if you can.

1. Check the power, network, disk space and clocks on **every** monitor host.
2. Check each monitor's status and logs on its own host. With cephadm, run `cephadm ls` to find its service name, then `cephadm logs --name mon.<id>`.
3. Try to bring the existing monitors back first. **Most of them must be running** for the cluster to work.
4. If you can't, follow [Removing Monitors from an Unhealthy Cluster](https://docs.ceph.com/en/latest/rados/operations/add-or-rm-mons/). You must stop **all** monitors, then edit a copy of the monitor map taken from a surviving one. Those commands are for package installs, so ask for help if you use cephadm.
5. If every monitor's data is lost, see [Troubleshooting Monitors](https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-mon/). **Stop and get expert help.**

!!! danger "Don't use our old rebuild command"
    It skipped the step that collects the cluster maps from **every OSD host**. OSDs must
    be stopped for that step. The official steps also rebuild the login keys, and back up
    each monitor's old data before replacing it. See "Recovery using OSDs" in
    [Troubleshooting Monitors](https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-mon/).

---

## Backup Schedule Recommendations

| Data type | Method | Frequency | Retention |
|-----------|--------|-----------|-----------|
| RBD images (VM disks) | `rbd snap create` + `rbd export-diff` | Daily | 7 days |
| CephFS directories | `.snap/` snapshot, **plus a copy on another system** | Daily | 7–14 days |
| Cluster settings, keys and config-key store | `ceph-config-export.sh`, encrypted and stored elsewhere | Weekly, and after changes | Set by your security policy |
| RGW object data (DR) | Multisite sync, **plus separate backups**: syncing can copy deletions too | Continuous | Set by your backup policy |

Snapshots are cheap (copy-on-write) and do not require cluster downtime. Full image exports consume storage equal to the image size; use `export-diff` for incremental backups after the first full export.

## See also

- [Ceph — Procedures](../procedures/)
- [Ceph — Common Issues](../../troubleshooting/common-issues/)
- [Ceph — Health Checks](../health-checks/)

## Verify Backup Integrity

Being able to open or import a file doesn't prove you can use its data. The old example also **showed a login key on screen**.

1. Restore to a **new image in a test pool**. For incremental backups, restore the full backup first, then each change in order.
2. Connect it to an isolated test system. Check the file system and the application's data.
3. Note how long it took and how recent the data was, then have the test copy safely removed.

Snapshots are only crash-consistent unless you pause I/O first. They're also on the same cluster, so **they aren't backups**. See [RBD snapshots](https://docs.ceph.com/en/latest/rbd/rbd-snapshot/).
