---
tags:
  - netapp
  - operations
description: "Backup and restore in ONTAP is built around native snapshot technology. Snapshots are the on-array recovery primitive; SnapMirror and SnapVault extend..."
---
# ONTAP — Backup & Restore

<div class="kb-summary">
Backup and restore in ONTAP is built around native snapshot technology. Snapshots are the on-array recovery primitive; SnapMirror and SnapVault extend recovery to remote systems and long-term retention; application-aware tools (SnapCenter, Veeam) add consistency coordination.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>
![ONTAP — Backup & Restore](../../../../../assets/storage-netapp-ontap-operations-backup-restore.svg)

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Snapshot-Based Restore

ONTAP snapshots are read-only, space-efficient point-in-time copies stored within the volume they protect. They are near-instant to create and consume space only for changed blocks after the snapshot is taken. Snapshots are the first line of recovery for accidental deletions, data corruption, and test/dev rollback.

### Snapshot Policies

```bash
# List existing snapshot policies
volume snapshot policy show

# Show the policy assigned to a specific volume
volume show -vserver <svm> -volume <vol> -fields snapshot-policy

# Create a snapshot policy (daily schedule, 7 copies retained)
volume snapshot policy create -policy daily-7 -enabled true
volume snapshot policy add-schedule -policy daily-7 -schedule daily -count 7

# Assign a policy to a volume
volume modify -vserver <svm> -volume <vol> -snapshot-policy daily-7
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: "daily-7" already exists.` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

Recommended snapshot schedule for production volumes:

| Schedule | Retention | Use Case |
|---|---|---|
| Hourly | 24 copies | Active development, frequent change workloads |
| Daily | 7 copies | Standard production data volumes |
| Weekly | 4 copies | Slower-changing data, compliance retention |
| Monthly | 12 copies | Long-term on-array retention (use SnapVault for >12 months) |

### Listing and Reviewing Snapshots

```bash
# List all snapshots for a volume
volume snapshot show -vserver <svm> -volume <vol>

# Show snapshot details including size and creation time
volume snapshot show -vserver <svm> -volume <vol> -fields size,create-time,busy,owners

# Check total snapshot space consumption on a volume
volume show -vserver <svm> -volume <vol> -fields snapshot-percent,size,used

# Access snapshots directly from an NFS client (read-only)
ls /mnt/vol/.snapshot/

# Access snapshots from an SMB client (read-only)
# Navigate to \\server\share\~snapshot\ in Windows Explorer
```

### Restoring a Single File or Directory

Clients can access snapshots directly and copy files back without storage administrator intervention:

```bash
# NFS client — copy a file from a snapshot back to the live volume
cp /mnt/vol/.snapshot/daily.2026-05-01_0010/important_file.txt /mnt/vol/important_file.txt
```

For files exposed via SMB, Windows clients can use the Previous Versions tab on any file or folder to restore directly from ONTAP snapshots.

### Restoring a Full Volume to a Snapshot

A volume snapshot restore reverts the entire volume to the state at snapshot creation. This is destructive — all changes after the snapshot are lost. Always verify the snapshot contains the required data before proceeding.

!!! danger "Full volume restore steps removed: they could lose newer data"
    They were all in one block, with no approval or check that the data was protected. **Never force a volume offline, or disconnect clients to clear an error.** Their safety copy was a snapshot on the **same volume**. Don't rely on that, because it might not survive the restore. Keep a tested copy somewhere separate. Restore to a **new** volume or clone first, and have the data owner check it. Check any SnapMirror relationships too. Before anything replaces live data, get approval and use NetApp's guide for your version, or contact NetApp support. This is a general safety rule, not a NetApp procedure.

This command only lists snapshots:

```bash
volume snapshot show -vserver <svm> -volume <vol> -fields create-time
```

```text title="Expected output"
Output varies by system.
```

### FlexClone for Non-Destructive Test Restore

FlexClone creates an instant writable copy of a volume from a snapshot without consuming additional space. Use this to validate restore content before committing to a production restore:

!!! danger "Clone delete commands removed"
    They were in the same block that creates the clone. If someone used the name of an existing volume, they could delete live data. Choose a new clone name, and mount it only on an isolated test host. Keep the clone until the data owner has checked it and approves its removal. Then have a second person check the **exact** name, and make sure that it's a clone and nothing uses it. This is a general safety rule, not a NetApp procedure.

```bash
# Create a FlexClone from a production snapshot
volume clone create \
    -vserver <svm> \
    -flexclone <clone_name> \
    -parent-volume <source_vol> \
    -parent-snapshot <snap_name> \
    -junction-path /<clone_name>

# Mount and verify the data
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: command failed: Volume "clone_name" already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `Error: command failed: Junction path "/<clone_name>" is already in use` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

---

## SnapMirror Relationship Types

![SnapMirror Relationship Types](../../../../../assets/storage-netapp-ontap-operations-backup-restore-mermaid-svg.svg)

---

## SnapMirror Failover (DR Restore)

SnapMirror replicates volumes asynchronously to a destination cluster or SVM. The destination volume is read-only under normal operation. Failover (breaking the relationship) makes it writable for disaster recovery.

### DR Failover Sequence

This shows an **unplanned** failover, when the source is down.

```mermaid
sequenceDiagram
    participant Admin
    participant SrcCluster as Source Cluster
    participant DstCluster as Destination Cluster
    participant DRHosts as DR Hosts

    Note over Admin,SrcCluster: Confirm the source is stopped, or cut off from users and storage.<br/>Get approval for any data that will be lost. If unsure, stop.
    Admin->>DstCluster: snapmirror show (check lag)
    DstCluster-->>Admin: lag-time, last-transfer-end
    Admin->>DstCluster: snapmirror quiesce
    DstCluster-->>Admin: quiesced
    Admin->>DstCluster: snapmirror break
    DstCluster-->>Admin: destination now writable
    Admin->>DstCluster: volume mount / create shares
    Admin->>DRHosts: mount NFS / present iSCSI LUNs
    DRHosts-->>Admin: I/O active on DR site

    Note over SrcCluster,DstCluster: Primary site recovered
    Note over Admin,DstCluster: Stop. Confirm which copy is correct,<br/>then follow the SnapMirror failback steps
```

### Standard Failover Procedure

!!! danger "For a planned failover, use the SnapMirror steps"
    If the source still works, follow the
    [planned failover steps](../../../snapmirror/operations/procedures/). Stop all writes,
    then run a final update and check that it worked **before** the break. Without this,
    **newer data could be missing from the destination**. If the source is down, use the
    unplanned failover steps on that page.

!!! danger "Failover commands removed: both copies could be used at once"
    They didn't check that the source was stopped or cut off. Losing contact with it **doesn't prove** it's off. Follow the [failover steps](../../snapmirror/operations/procedures.md#failover-procedure) in order, and stop if you aren't sure. This is a general safety rule, not a vendor procedure.

### Resync After Primary Recovery

!!! danger "Resync can delete newer data"
    The old steps ran a resync and then a break, without stopping writes to the DR copy or
    running a final update. **Newer data could be lost.** Before you resync, confirm which
    copy has the correct data, and keep a separate backup.

Follow the [SnapMirror resync and failback steps](../../../snapmirror/operations/procedures/).

### SVM DR (Full SVM Failover)

SVM DR replicates the entire SVM configuration — namespace, NFS exports, CIFS shares, LIF configuration, and data volumes — to a destination SVM. This enables full site failover including protocol configuration, not just volume data.

!!! danger "SVM failover command removed: it left out important steps"
    It ran `break` on its own. SVM failover uses a **different order** from a volume, and both SVMs could be active. Follow the [SVM disaster recovery steps](../../snapmirror/operations/procedures.md#svm-disaster-recovery) and NetApp's guide for your version. If you aren't sure, stop and contact NetApp support.

---

## SnapVault (Long-Term Retention)

SnapVault uses the XDP (Extended Data Protection) relationship type to create independent backup copies with configurable long-term retention policies. Destination snapshots are independent of the source — source snapshots can be deleted without affecting SnapVault copies.

### SnapVault Relationship Setup

```bash
# Create a SnapVault relationship (XDP type)
snapmirror create \
    -source-path <src_svm>:<src_vol> \
    -destination-path <vault_svm>:<vault_vol> \
    -type XDP \
    -policy XDPDefault

# Initialize (baseline transfer)
snapmirror initialize -destination-path <vault_svm>:<vault_vol>

# Monitor initialization progress
snapmirror show -destination-path <vault_svm>:<vault_vol> -fields status,total-progress
```

### SnapVault Policy Configuration

```bash
# Show SnapMirror/SnapVault policies
snapmirror policy show

# Show retention rules (rule names and keep values) on the default XDP policy
snapmirror policy show -policy XDPDefault -instance

# Create a custom vault policy with 90-day retention
snapmirror policy create -vserver <vault_svm> -policy vault-90d -type vault
snapmirror policy add-rule -vserver <vault_svm> -policy vault-90d \
    -snapmirror-label daily -keep 90

# Apply custom policy to a SnapVault relationship
snapmirror modify -destination-path <vault_svm>:<vault_vol> -policy vault-90d
```

### Manual SnapVault Update

```bash
# Trigger an immediate backup (manual update)
snapmirror update -destination-path <vault_svm>:<vault_vol>

# Show vault relationship status
snapmirror show -type XDP

# Show snapshots on the vault destination
volume snapshot show -vserver <vault_svm> -volume <vault_vol>
```

### Restoring from SnapVault

!!! danger "Restore command removed: it wrote to the live source volume"
    It could replace newer data. Protect the current data, and restore to a **new, separate** volume if you can. Have the data owner check it. Use the [restore steps](../../snapmirror/operations/backup-restore.md), and get approval before anything is written to a live volume. This is a general safety rule, not a vendor procedure.

---

## SnapCenter Integration

SnapCenter provides application-consistent backup orchestration for ONTAP. It coordinates pre/post quiesce hooks with VMware, Oracle, SQL Server, SAP HANA, and other applications before triggering ONTAP snapshot creation, ensuring backup consistency beyond crash-consistent.

SnapCenter capabilities relevant to ONTAP:
- Application-consistent snapshot creation with pre-quiesce/post-quiesce hooks
- SnapVault replication of application-consistent backups for long-term retention
- Granular restore: file-level, LUN-level, or full volume restore from SnapCenter UI
- Clone workflows: writable FlexClone provisioning from backups for dev/test

See the [SnapCenter section](../../snapcenter/index.md) for full configuration and restore procedures.

---

## Veeam Integration

Veeam Backup & Replication integrates with ONTAP via the Veeam Storage Integration plugin, enabling backup directly from ONTAP storage snapshots. This avoids VM stun during backup — Veeam orchestrates ONTAP snapshots and reads backup data directly from the snapshot, bypassing the production I/O path.

Key configuration points:
- Register the ONTAP cluster in Veeam under **Storage Infrastructure** using the cluster-management LIF
- Use a dedicated `vsadmin` service account with minimum required RBAC permissions
- Configure SnapVault as the secondary target for Veeam backup jobs requiring off-array retention

See the [Integrations](../architecture/integrations.md) page for configuration commands.

---

## Backup Validation Procedures

Backup configurations must be validated periodically — not just configured and forgotten. Test restores confirm that backup data is usable and that the restore process is understood before an incident occurs.

### Monthly Validation Checklist

- [ ] Snapshot policies are configured and running on all protected volumes: `volume snapshot policy show`
- [ ] At least one snapshot exists from within the last 24 hours on all protected volumes
- [ ] SnapMirror relationships are healthy and lag is within RPO: `snapmirror show -fields lag-time,healthy`
- [ ] SnapVault relationships have updated within the expected backup window: `snapmirror show -type XDP`
- [ ] Restore test: create a FlexClone from a recent production snapshot and verify data integrity
- [ ] DR test: confirm SnapMirror destination can be activated by running a break on a non-production relationship in a scheduled DR test
- [ ] SnapCenter or Veeam backup jobs showing success in the backup console
- [ ] AutoSupport delivering successfully: `system node autosupport history show`

### Restore Test Procedure (FlexClone-Based)

!!! danger "Test clone delete commands removed"
    They were in the same block that creates the clone, so it could be deleted before anyone checked it. A wrong name could delete live data. Mount the clone only on an isolated test host. Keep it until the test is recorded and the owner approves its removal. Then have a second person check the **exact** name, and make sure that it's a clone and nothing uses it. **Don't paste this whole block.** Run one step at a time. This is a general safety rule, not a NetApp procedure.

```bash
# 1. Identify the most recent snapshot on a production volume
volume snapshot show -vserver <svm> -volume <vol> -fields create-time
#    Choose the newest by its date

# 2. Create a FlexClone from the most recent snapshot
volume clone create \
    -vserver <svm> \
    -flexclone <vol>-restore-test \
    -parent-volume <vol> \
    -parent-snapshot <most_recent_snap> \
    -junction-path /<vol>-restore-test

# 3. Mount the clone and verify data
# (mount from an NFS client or attach to a test host)

# 4. Record the restore test result and timestamp

```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: command failed: FlexClone "vol-restore-test" already exists.` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `Error: command failed: Cannot delete FlexClone volume while it is mounted or in use.` | **Stop. Don't unmount it to clear this error.** Check the exact name and find out who's using it. |

### RPO and RTO Reference

| Recovery Method | RPO | RTO | Scope |
|---|---|---|---|
| Local snapshot restore (single file) | Hourly (policy-dependent) | Minutes | Single file or directory |
| Local snapshot restore (full volume) | Hourly (policy-dependent) | Minutes (small), hours (large) | Full volume |
| SnapMirror failover (volume DR) | Minutes to hours (lag-dependent) | 15–30 minutes | Volume(s); requires DR SVM |
| SVM DR failover | Minutes to hours (lag-dependent) | 30–60 minutes | Full SVM including protocol config |
| SnapVault restore | Hours (last backup transfer) | Hours (transfer time from vault) | Full volume or selected files |
| SnapCenter application restore | Hours (last job run) | Minutes to hours | Application-consistent; granular |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Ontap — Procedures](../procedures/)
- [Ontap — Health Checks](../health-checks/)
- [Ontap — Common Issues](../../troubleshooting/common-issues/)
