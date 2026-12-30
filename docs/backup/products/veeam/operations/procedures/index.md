---
tags:
  - veeam
  - operations
description: "Everyday Veeam tasks: jobs, stop and disable, add machines, replication, passwords, space, scale-out extents, delete backups, planned work."
---
# Veeam — Procedures

<div class="kb-summary">
Daily tasks in Veeam, step by step.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
a: "Look: is a job\nor restore running?"
b: "Change"
c: "Run one job"
d: "Write it down"
a -> b
b -> c
c -> d
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** Backup Administrator. Backup Operator is enough to start and stop jobs
- **Changes:** jobs, storage and settings. **Read the warnings before you delete something**
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values

## Jobs

### Start, Stop, Turn Off

| Task | How |
|---|---|
| Start | **Home > Jobs** > right-click > **Start** |
| Start again only what failed | Right-click > **Retry** |
| Stop, and finish the machine that's running now | **Stop** > **Gracefully** |
| Stop now | **Stop** > **Immediately**. Machines in progress get no new restore point |
| Turn off for some days | **Disable**. **The health check of the job still runs** |

**A disabled job is easy to forget.** Write down who turned it off and until when. [The script](../scripts/index.md) lists disabled jobs.

### Add a Machine

Best: give the machine the **tag** that the job uses. Check the next day that it was backed up.

Otherwise: right-click the job > **Edit** > **Virtual Machines** > **Add**.

### Remove a Machine

1. Take the tag away, or take the machine out of the job
2. **Its backups stay.** They're deleted only if **Remove deleted items data after** is on in the job. **Check this number first**
3. Need it for years? Right-click the machine > **Export backup** makes one full file that no job touches

### New Full Backup

Right-click the job > **Active Full**. Do this when a restore point is damaged, or after you changed the block size. **Check the free space first.**

## Replication

A replica is a second VM that's always ready.

1. **Home > Replication Job > Virtual machine > VMware vSphere**
2. Choose machines, target host and the number of restore points
3. If the other site has other networks, turn on **Network remapping** and **Re-IP**
4. Put the backup server at the **target** site. Otherwise you can't fail over when the main site is down
5. Test it with SureReplica, or with a failover and **Undo failover**

**A replica isn't a backup.** It copies mistakes and viruses, too.

To use it: [Failover](../backup-restore/index.md#replica-use-the-second-machine).

## Passwords

1. Change the password in the target system
2. Main menu > **Credentials and Passwords** > **Datacenter Credentials** > **Edit**
3. Right-click the server > **Rescan**
4. Start one job that uses the account

## Space on a Repository

Which backups use it? **Backup Infrastructure > Backup Repositories** shows free space. **Home > Backups > Disk** > right-click > **Properties** shows the size.

Do this in order:

1. Is something new in a job, or did one machine change a lot?
2. Shorten the retention. **Space comes back only after the next runs**, and not for locked files
3. Move old backups to the capacity tier: **Scale-out repository > Edit > Capacity Tier**
4. Add disks, or another extent

### Delete Backups

!!! danger "This can't be undone"
    Right-click > **Delete from disk** removes **all restore points** of the machine, also the weekly and monthly ones. **Orphaned** doesn't mean useless: it only means that the job is gone. It may be the last backup of an old server.

    Before you delete: ask the owner, look at the newest date, and check that another copy exists.

**Remove from > Configuration** only removes the entry. The files stay, and you can import them again.

Never delete backup files directly in the folder. One missing file breaks all later restore points.

## Scale-Out Repository

| You want to | Do this |
|---|---|
| Service an extent for a short time | Right-click the extent > **Maintenance mode**. No backup **and no restore** from it |
| Stop using an extent slowly | **Seal extent.** Retention empties it. Jobs make a new full backup elsewhere |
| Empty an extent now | **Maintenance mode**, then **Evacuate backups**. Then remove it |

If an extent in maintenance mode holds a part of the running chain, the job fails. First make an active full backup.

## Service a Proxy or Repository

1. Disable the proxy: right-click > **Disable proxy**. Wait until no running job uses it
2. For a repository: disable the jobs that use it, and wait until **Home > Last 24 Hours > Running** is empty
3. Do the work
4. Turn everything on again. Right-click the server > **Rescan**
5. Start one job

## Restart the Backup Server

1. **Home > Last 24 Hours > Running** must be empty: no job, no restore, no Instant Recovery
2. Disable jobs that would start in the next hour
3. Restart
4. Open the console, and turn the jobs on again

**A stopped job doesn't continue where it was.** It starts again at the next run. After a sudden stop, check for [forgotten snapshots](../../troubleshooting/common-issues/index.md#snapshot-stays-on-the-vm).

## See also

- [Backup and Restore](../backup-restore/index.md)
- [CLI Reference](../cli-reference/index.md)
