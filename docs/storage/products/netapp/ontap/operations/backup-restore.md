---
tags:
  - netapp
  - ontap
  - operations
description: "Snapshots in ONTAP: schedules, getting files back, testing with a clone, and what protects you when the whole system is lost."
---
# ONTAP — Backup & Restore

<div class="kb-summary">
Get files back from a snapshot, and know what a snapshot does not protect.

*Applies to: ONTAP 9*
</div>

!!! note "What was checked"
    Commands and options were compared with NetApp's [ONTAP command reference](https://docs.netapp.com/us-en/ontap-cli/index.html). Nothing here was run on a real cluster. **ASA r2** systems (such as ASA A70) work differently, so use NetApp's own pages for them.

**A snapshot isn't a backup.** It's in the same volume, on the same disks. For a lost system, you need a copy somewhere else.

| What happened | Use |
|---|---|
| A file was deleted or changed | Snapshot |
| A whole volume is wrong | Snapshot, first as a **clone** |
| The system or site is lost | [SnapMirror](../../snapmirror/operations/procedures.md#failover-procedure) |
| You need data from last year | Long-term copy ([SnapMirror vault](../../snapmirror/operations/backup-restore.md)) or backup software |
| An attacker with admin rights | Copies that nobody can delete, such as locked snapshots or offline copies |

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
w: "What is wrong?"
f: "Copy it from\n.snapshot"
c: "Clone the snapshot,\ncheck, copy back"
s: "SnapMirror or\nbackup software"
w -> f: "one file"
w -> c: "a volume"
w -> s: "the system"
```

## Before you begin

- **Access:** users can get files back themselves. The other steps need `admin` or `vsadmin`
- **Stop the damage first:** if data is still being changed or encrypted, disconnect that server
- **Don't delete snapshots** to make room while you look for data

## Snapshot Schedule

```bash
volume snapshot policy show
volume show -vserver svm1 -fields snapshot-policy,percent-snapshot-space
```

The policy `default` keeps **6 hourly, 2 daily and 2 weekly** snapshots. If that's too short:

```bash
volume snapshot policy create -vserver svm1 -policy daily14 -enabled true -schedule1 hourly -count1 24 -schedule2 daily -count2 14
volume modify -vserver svm1 -volume vol_app01 -snapshot-policy daily14
volume snapshot show -vserver svm1 -volume vol_app01
```

- **Longer means more space.** Each snapshot keeps the old version of what has changed
- **Databases and VMs** need software that pauses the app, such as [SnapCenter](../../snapcenter/index.md). Without it, the copy is like after a power cut

## Get One File Back

**The user can do it:**

- **Linux:** `cp -p /mnt/app01/.snapshot/daily.2026-12-30_0010/report.txt /mnt/app01/report-restored.txt`
- **Windows:** right-click the folder, then *Properties → Previous Versions*

**The administrator** can also restore it inside ONTAP. This is quick, even for a very large file or a LUN:

```bash
volume snapshot restore-file -vserver svm1 -volume vol_app01 -snapshot daily.2026-12-30_0010 -path /report.txt -restore-path /report-restored.txt
```

!!! danger "Always use `-restore-path`"
    Without it, the current file is **overwritten**. Folders can't be restored this way.

## Get a Whole Volume Back

**Don't start with a full restore.** `volume snapshot restore` puts the whole volume back, and everything newer is lost. A clone shows you the old data **next to** the new data:

```bash
volume snapshot show -vserver svm1 -volume vol_app01 -fields create-time
volume clone create -vserver svm1 -flexclone vol_app01_check -parent-volume vol_app01 -parent-snapshot daily.2026-12-30_0010 -junction-path /vol_app01_check
```

1. Mount the clone on a **test server**, and have the owner of the data check it
2. Copy back only what's needed
3. If really everything must go back, get approval, protect the newer data first, and follow NetApp's [restore steps](https://docs.netapp.com/us-en/ontap/data-protection/restore-contents-volume-snapshot-task.html). If the volume has SnapMirror copies, they must be updated straight afterwards
4. Remove the clone later. Have a second person check the **exact** name, because it looks like the real volume

## Settings of the Cluster

ONTAP saves its own settings by itself, and stores them [on several nodes](https://docs.netapp.com/us-en/ontap/system-admin/config-backup-file-concept.html). **No user data is in it.** Send a copy to another place too (advanced rights):

```bash
set -privilege advanced
system configuration backup show
system configuration backup settings modify -destination https://backup.example.com/ontap/ -username ontapbackup
system configuration backup settings set-password
set -privilege admin
```

**Restoring them** is a job for NetApp Support.

## Test It

Once a quarter, and write down how long it took:

1. Get one file back from a snapshot
2. Clone a volume, and open the data on a test server
3. Test the [SnapMirror failover](../../snapmirror/operations/procedures.md#test-failover)

**How much you can lose** is the time since the last snapshot or transfer. **How long it takes** is what your test shows, not what a table says.

## Verify

- The owner has opened the restored data
- `volume snapshot show` lists a snapshot from today for each important volume
- `snapmirror show -healthy false` lists nothing

## See also

- [SnapMirror](../../snapmirror/index.md)
- [SnapCenter](../../snapcenter/index.md)
- [Procedures](procedures.md)
