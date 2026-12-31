---
tags:
  - netapp
  - operations
description: "How to restore files or a full volume from a SnapMirror destination, and where to find the failover steps."
---
# SnapMirror — Backup & Restore

<div class="kb-summary">
How to restore files or a full volume from a SnapMirror destination, and where to find the failover steps.

*Applies to: SnapMirror*
</div>
![SnapMirror — Backup & Restore](../../../../../assets/storage-netapp-snapmirror-operations-backup-restore.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

---

## How SnapMirror Fits into Backup and Restore

SnapMirror copies snapshots to another volume. A mirror can also copy deletions and damage,
so keep older snapshots or a separate backup too. For backups that work with your
applications, use [SnapCenter](../../snapcenter/index.md).

- **Switch to the DR copy:** use [Failover](../procedures/#failover-procedure).
- **Switch back:** use [Failback](../procedures/#failback).
- **Restore older data:** use the steps below.

## Restore files with a clone

A clone lets you copy files without changing the destination volume. Delete it when you
finish, because it keeps its parent snapshot in use.

```bash
# On the destination cluster
volume snapshot show -vserver svm_vault -volume vol1_vault

volume clone create -vserver svm_vault -flexclone vol1_recovery -type RW \
  -parent-volume vol1_vault -parent-snapshot <snapshot-name>
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/volume-clone-create.html
```

Give only the recovery host access to the clone. Copy the files you need, and check them
before you delete the clone. **Check the volume name twice** so you don't delete the vault.

## Restore a full volume from a vault

!!! danger "Don't break the vault or reverse it"
    NetApp says to use `break` on a vault **only when preparing to go back to an older
    ONTAP version**. Use `snapmirror restore` instead.

This **deletes newer data on the target volume** and interrupts access:

1. Ask the application owner to confirm the snapshot and that newer data can be lost.
   Save any newer data you need. If you aren't sure, restore to a new volume instead.
2. Check the type of the target volume:
    - **Existing read-write volume:** it must share a snapshot with the vault. An **empty
      read-write** volume won't work.
    - **New volume:** use an **empty data protection (DP)** volume. This copies everything.
3. Stop the applications and all client access. SMB traffic must be stopped.
4. If the target has compression turned on but the vault doesn't, turn it off on the
   target. Turn it back on after the restore.
5. Run the restore on the **original source** cluster. Read the warning before you answer.

```bash
# Original source cluster. The FIRST path is the vault. The SECOND will be overwritten.
snapmirror restore -source-path svm_vault:vol1_vault \
  -destination-path svm1:vol1 -source-snapshot <snapshot-name>
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/data-protection/restore-volume-snapvault-backup-task.html
```

After the restore succeeds, remount the volume. Turn its quota rules back on, because the
restore turns them off. Check the data and start the applications, then check that SnapMirror
is still protecting the volume. These steps are for **FAS, AFF and ASA systems, not ASA r2**.

## Recover a storage VM

Follow the [SVM disaster recovery](../procedures/#svm-disaster-recovery) notes. If you used
`-identity-preserve true`, don't run both SVMs at the same time.

---

## Verify

- The job succeeded, and the application owner has checked the restored data
- Clients, quotas and compression are set up correctly
- The relationship is healthy, and its lag is within your RPO

---

## See also

- [Cloud and S3](../object-storage/)
- [Snapmirror — Procedures](../procedures/)
- [Snapmirror — Health Checks](../health-checks/)
- [Snapmirror — Common Issues](../../troubleshooting/common-issues/)
