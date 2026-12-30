---
tags:
  - operations
  - veeam
description: "Choose a Veeam backup method: forever forward or forward incremental, active or synthetic full, GFS, health check, compact, Fast Clone and copy modes."
---
# Veeam — Backup Methods and Job Settings

<div class="kb-summary">
Which backup method fits, and what do the job settings really do?

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: down
q: "Regular full backups\nturned on in the job?"
n: "Forever forward incremental:\none full, then increments"
y: "Forward incremental:\nseveral fulls, short chains"
s: "Synthetic full:\nbuilt in the repository"
a: "Active full:\nread again from the source"
q -> n: "no"
q -> y: "yes"
y -> s
y -> a
```

!!! note "What was checked"
    The facts come from Veeam's guides, read in December 2026. **Nothing was run on a real Veeam server.** Each section links to its source. Try everything on a test system first.

## Before you begin

- **Access:** Backup Administrator, to change jobs
- **Changes:** new settings count from the next run. A full backup needs time and space, so check the free space first
- **Where:** right-click the job > **Edit** > **Storage** > **Advanced**

## The Two Methods

You don't pick the method by name. **The full backup settings in the job decide it.**

| | Forever forward incremental | Forward incremental |
|---|---|---|
| You get it when | No synthetic and no active fulls are planned | At least one of them is planned. **This is the default, with synthetic fulls** |
| Files | One `.vbk`, then `.vib` files | Several `.vbk`, each with its own `.vib` files |
| Space | Less | More |
| If a file is damaged | The whole chain is at risk | Only one short part of it |
| Load on the repository | Medium, because files are merged | Lowest, but higher on days with a synthetic full |
| Extra care | Plan a *compact* | None |

*Reverse incremental* is deprecated. You can't choose it for new jobs in version 13. Old jobs that use it go on working after the upgrade.

Source: [Backup methods](https://helpcenter.veeam.com/docs/vbr/userguide/backup_methods.html), [Forward incremental](https://helpcenter.veeam.com/docs/vbr/userguide/forward_incremental_backup.html)

## Synthetic or Active Full

| | Synthetic full | Active full |
|---|---|---|
| Where the data comes from | Files that are already in the repository | The source, all of it again |
| Load on network and production | Low. Only the newest changes are read | High |
| Good for | Normal weekly fulls | After a damaged backup |

- A planned full also runs on a day when the job itself has no run. It starts at the job's normal time
- **If both are planned for the same day, only the active full is made**
- Each is made once a day at most. A second run that day is incremental
- An active full isn't made if the job is disabled or has no schedule
- **Chained jobs:** if a job starts *after another job*, and the first job doesn't run that day, the full isn't made
- **Object storage:** you can't plan synthetic fulls by themselves there. You need GFS

Source: [Active full](https://helpcenter.veeam.com/docs/vbr/userguide/active_full_backup.html), [Synthetic full](https://helpcenter.veeam.com/docs/vbr/userguide/synthetic_full_backup.html), [How a synthetic full works](https://helpcenter.veeam.com/docs/vbr/userguide/synthetic_full_hiw.html)

## Why You See More Points than You Set

**Forever forward:** when the limit is passed, Veeam merges the oldest increment into the full. The number of points stays close to your setting.

**Forward:** Veeam deletes a full and its increments **together**, and only when the last of them is too old.

Veeam's example: retention is 3 days, and fulls are made on Sunday and Thursday. The first chain is only deleted on the next Sunday. **Until then, the repository holds a week of backups, not 3 days.** Plan the space for that.

Source: [Forever forward retention](https://helpcenter.veeam.com/docs/vbr/userguide/retention_forever_incremental.html), [Forward retention](https://helpcenter.veeam.com/docs/vbr/userguide/retention_incremental.html)

## Long-Term Retention (GFS)

GFS puts a weekly, monthly or yearly mark on a full backup. A marked file can't be changed or deleted until the mark is removed.

- **For backups on disk, GFS makes no full backup.** For a monthly mark, you need at least one full each month
- For object storage, Veeam makes a synthetic full if no active full fits
- If no full is made on the chosen day, Veeam waits and marks the next one
- Only backups made **after** you save the setting get a mark
- Don't mix it with forever forward. A marked full can't be merged, so **the normal retention stops working**
- It doesn't work with reverse incremental, or on repositories with rotated drives

Source: [GFS retention](https://helpcenter.veeam.com/docs/vbr/userguide/gfs_retention_policy.html), [How marks are set](https://helpcenter.veeam.com/docs/vbr/userguide/gfs_how_flags_assigned.html)

## Health Check

It reads the **newest restore point** again and compares it with stored checksums. It doesn't check older points, and it doesn't start the machine. For that, use [SureBackup](../backup-restore/index.md#prove-it-surebackup).

- Setting: **Perform backup files health check**. The planned time is 5:00 on the last Saturday of the month
- It only runs when nothing else uses the backup, and stops if another task starts
- If it finds damage, the job ends with **Error**, and Veeam reads the data from the source again
- With network storage or a deduplication appliance, the gateway server does the work. Put it close to the storage

!!! warning "Immutable Linux repository"
    Veeam can't repair files there. It only marks the point as damaged. **Run an active full.** Until you do, each new run ends with **Error**.

Source: [Health check](https://helpcenter.veeam.com/docs/vbr/userguide/backup_health_check.html)

## Compact

Merging makes the full file big and scattered over the disk. **Defragment and compact full backup file** writes it again, clean.

- Only for forever forward (and old reverse incremental) jobs. It doesn't run with planned fulls
- The default is the last Saturday of the month
- **It needs free space for one more full backup**
- It isn't done for files that were moved to object storage

Source: [Compact](https://helpcenter.veeam.com/docs/vbr/userguide/backup_compact_file.html)

## Fast Clone

Fast Clone points to blocks that are already on the disk, instead of copying them. Synthetic fulls, merges and compacts get faster and need less space.

| Repository | Needs |
|---|---|
| Linux | XFS with *reflink* and CRC on |
| Windows | Windows Server 2016 or later, with ReFS 3.1 or later |
| SMB share | SMB 3.1.1, and ReFS 3.1 or later behind it |
| Deduplication appliance | Support from the maker, for example Data Domain, StoreOnce or ExaGrid |

- **Scale-out repository:** use the *Data Locality* policy. If the files of a chain are on different extents, Fast Clone isn't used
- If you copied old backups there by hand, make an active full first

Source: [Fast Clone](https://helpcenter.veeam.com/docs/vbr/userguide/backup_repository_block_cloning.html)

## Backup Copy Modes

| | Immediate | Periodic |
|---|---|---|
| When | As soon as a new point exists | On a schedule, only the newest point |
| Database logs | Can be copied | **Not copied** |
| Backups from enterprise plug-ins | Yes | No, except MongoDB |

A copy job has **its own retention**. It doesn't follow the first job.

Source: [Copy modes](https://helpcenter.veeam.com/docs/vbr/userguide/backup_copy_modes.html), [Copy retention](https://helpcenter.veeam.com/docs/vbr/userguide/backup_copy_retention.html)

## Quick Backup

An extra incremental for one VM, for example before a change. The VM must already be in a job and have a full backup. If several jobs contain it, Veeam uses the one with the newest point.

Source: [Quick backup](https://helpcenter.veeam.com/docs/vbr/userguide/quick_backup.html)

## See also

- [How It Works](../../architecture/how-it-works/index.md)
- [Design Standards](../../architecture/design-standards/index.md)
- [Procedures](../procedures/index.md)
