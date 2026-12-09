---
tags:
  - dell
  - operations
description: "Dell PowerScale OneFS backup and restore: SnapshotIQ, restores from /ifs/.snapshot, SyncIQ, NDMP and cluster configuration export, from Dell's OneFS 9.13 guides."
---
# PowerScale — Backup & Restore

<div class="kb-summary">
Protecting PowerScale data with Dell's OneFS features: SnapshotIQ snapshots and schedules, restoring from the /ifs/.snapshot directory, SyncIQ replication to another cluster, NDMP backup, and exporting the cluster configuration, with commands from Dell's OneFS 9.13 guides.

*Applies to: PowerScale (Isilon) 9.x*
</div>

![PowerScale — Backup & Restore](../../../../../assets/storage-dell-powerscale-operations-backup-restore.svg)

## Before you begin

<!-- b1-ps -->
Commands come from Dell's **PowerScale OneFS 9.13 CLI Administration Guide** and **CLI Command Reference**. Nothing was
run on a real cluster. A snapshot on the same cluster isn't a backup: keep a copy on another system too.

## Protection Options

| Feature | What it protects against | Where the copy is |
|---|---|---|
| SnapshotIQ | Deleted or changed files | The same cluster |
| SyncIQ | Losing the cluster or site | Another PowerScale cluster |
| NDMP | Long-term retention and loss of both clusters | A backup application's storage |
| Configuration export | Losing the cluster's settings | A file you copy off the cluster |

## Snapshots

```text
isi snapshot schedules list
isi snapshot snapshots list
isi snapshot snapshots view <snapshot>
```

Create a schedule with `isi snapshot schedules create <name> <path> <pattern> <schedule> --duration <duration>`, or one
snapshot with `isi snapshot snapshots create <path> --name <name> --expires <time>`. Snapshots use space as data
changes, so watch capacity.

## Restore From a Snapshot

Snapshots are under the hidden directory `/ifs/.snapshot`. Dell's guide restores a file by copying it:

```text
ls /ifs/.snapshot/<snapshot-name>/<directory>
cp -a /ifs/.snapshot/<snapshot-name>/<directory>/<file> /ifs/<directory>/<file>_restored
```

Windows users can restore from Previous Versions if the Shadow Copy Client is installed. Reverting a whole directory
overwrites it; see the steps and warnings in [Procedures](procedures.md#revert-a-directory-to-a-snapshot).

## SyncIQ

```text
isi sync policies list
isi sync reports list
isi sync target list
```

Failover and failback steps are in [Procedures](procedures.md#synciq-failover). Test a failover regularly, and protect
replication traffic with [SyncIQ encryption](../security/encryption.md#synciq-traffic-encryption).

## NDMP

```text
isi ndmp settings global view
isi ndmp sessions list
isi ndmp contexts list
```

Set NDMP up with your backup application's PowerScale instructions and Dell's guide.

## Cluster Configuration Export

```text
isi cluster config exports create
isi cluster config exports list
```

Copy the export off the cluster and keep it with your other recovery records.

## Verify

- Snapshot schedules run, and a test file restores from a snapshot
- Every SyncIQ policy's last report is a success
- A test restore from NDMP backup works

---

## See also

- [Powerscale — Procedures](../procedures/)
- [Powerscale — Health Checks](../health-checks/)
- [Powerscale — Common Issues](../../troubleshooting/common-issues/)
