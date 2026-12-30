---
tags:
  - netbackup
  - operations
description: "Control NetBackup jobs and look after backup images: priority, retries, verify, duplicate, primary copy, import and expire, with the matching commands."
---
# NetBackup — Jobs and Backup Images

<div class="kb-summary">
Control running jobs, and check, copy, bring back or remove the backups that they made.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
j: "Job"
i: "Backup image\nin the catalog"
v: "Verify"
d: "Duplicate"
e: "Expired"
j -> i
i -> v
i -> d
i -> e: "time is over"
e -> i: "import"
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, read in December 2026. **Nothing was run on a real NetBackup server.** Each section links to its source. Try everything on a test system first.

## Before you begin

- **Access:** the RBAC Administrator role, or a role for jobs and the catalog
- **Changes:** looking and verifying change nothing. **Expire** and **cancel** do
- **Names:** replace anything in `<angle_brackets>` with your own values
- **Paths:** commands are for Linux, in `/usr/openv/netbackup/bin/admincmd/`. On Windows, they are in `install_path\NetBackup\bin\admincmd\`

## What You Can Do With a Job

| Action | Job state | Good to know |
|---|---|---|
| Cancel | Queued, active, incomplete or suspended | Child jobs stop too |
| Suspend | Active, **with checkpoints** | The job ends with status 157, which is only information |
| Resume | Suspended or incomplete | Goes on from the last checkpoint |
| Restart | Done, failed, canceled or suspended | Starts again with a **new job ID**. Not for *Backup now* jobs |
| Change priority | Queued | A higher number runs first |
| Delete | Done | Removes the entry in the list. Child jobs go too |

From the command line:

```bash
/usr/openv/netbackup/bin/admincmd/bpdbjobs -suspend <job_id>
/usr/openv/netbackup/bin/admincmd/bpdbjobs -resume <job_id>
/usr/openv/netbackup/bin/admincmd/bpdbjobs -cancel <job_id>
```

Source: [Manage jobs](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v130853137-173916263), [Status 157](https://docs.cohesity.com/docs/netbackup/11.3/44037985-173888468-0/v15099243-173888468), [bpdbjobs](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14660746-173888470)

## Which Job Runs First?

Priority goes from 0 to 99999. These are some defaults:

| Job | Default |
|---|---|
| Restore, catalog recovery | 90000 |
| Backup, catalog backup | **0** |

So a restore passes a waiting backup. Don't give all backups a high number, or this no longer works.

Source: [Default job priorities](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v40574692-173916263), [Restore priority](https://docs.cohesity.com/docs/netbackup/11.3/25435676-174078437-0/id-SF640591031-174078437)

## When Does a Failed Backup Run Again?

By default, NetBackup tries a schedule **2 times in 12 hours**. It waits 10 minutes between tries. After that, it stops until some of those tries are more than 12 hours old.

**Tries that you start by hand count too.** This is why a backup that you started and that failed may not run again in the evening.

Change it in **Hosts > Host properties > Global attributes > Schedule backup attempts**.

Source: [Global attributes](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v40147083-173916263)

## Find a Backup

**Catalog** in the web UI, or:

```bash
/usr/openv/netbackup/bin/admincmd/bpimagelist -client <client> -hoursago 48 -U
```

Write down the **backup ID**. It looks like `<client>_1234567890`. The commands below need it.

Source: [The Catalog utility](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v152563906-173916263), [bpimagelist](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14662243-173888470)

## Verify

Verify reads the whole backup, and compares it with the catalog.

```bash
/usr/openv/netbackup/bin/admincmd/bpverify -backupid <backup_id>
```

!!! warning "Verified doesn't mean that the restore works"
    Verify proves that the backup can be read. It **doesn't** compare it with the files on the client, and damage inside a block is still possible. **Only a test restore proves that.**

Source: [Verify backup images](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v41087594-173916263)

## Make Another Copy

1. **Catalog**, action **Duplicate**
2. Search, and select the backups
3. Choose the number of copies, the storage and the keep time
4. Look at the result on the **Activity** tab

```bash
/usr/openv/netbackup/bin/admincmd/bpduplicate -backupid <backup_id> -dstunit <storage_unit>
```

- A backup can have up to 10 copies
- An expired backup can't be copied
- **For a catalog backup, select all its child jobs**
- For copies each day, use a [lifecycle policy](../policies-lifecycles/index.md#lifecycle-policies) instead

Source: [Duplicate backup images](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v41087680-173916263), [bpduplicate](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14661169-173888470)

## The Primary Copy

NetBackup restores from the **primary copy**. This is normally the first one. If its storage is broken, tell NetBackup to use another one.

**For one backup:** **Catalog**, action **Duplicate**. Search for the copy, not for the primary copy. Select it, then **Set primary copy**.

**For all backups of one client:**

```bash
/usr/openv/netbackup/bin/admincmd/bpchangeprimary -copy 2 -cl <client> -sd <mm/dd/yyyy>
```

When the primary copy expires, the next copy takes over by itself, if there is one.

Source: [Promote a copy](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v41087634-173916263)

## Bring Back an Expired Backup

If the data is still on the tape or disk, you can **import** it. This also works for tapes from another NetBackup server.

1. **Catalog**, action **Phase I import**. NetBackup makes a list. **Nothing is imported yet**
2. **Catalog**, action **Phase II import**. Choose a date range that includes the backups, select them, and click **Import**

- Phase II without phase I fails, for example with *Unexpected EOF*
- For tape, phase I reads each tape. This takes time
- **The keep time starts again from today**
- You can't import a backup if a copy that isn't expired is still in the catalog

Source: [About importing](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v41087796-173916263), [Phase I](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v41087825-173916263), [Phase II](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v41087956-173916263), [Expired images](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v41087874-173916263)

## Expire a Backup

Expire means: forget this backup now. You can't restore from it any more.

The steps, with their warning, are in [Procedures](../procedures/index.md#expire-a-backup). Locked backups have [their own rules](../../security/detection-isolation/index.md#remove-a-locked-backup).

Source: [Expire backup images](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v41088127-173916263)

## Update Clients From the Primary Server

**VxUpdate** installs new versions on media servers and clients. You don't need another tool.

1. Put the signed packages in the repository on the primary server, with `nbrepo`
2. **Hosts > Deployment management**: make a deployment policy with the hosts
3. Give *precheck*, *staging* and *install* their own schedules, so the slow copying is done before the window

**You can only cancel a job that still waits.** Once it's active, it runs to the end. The right order for an upgrade is in [Install and Upgrade](../install-upgrade/index.md#the-order).

Source: [About VxUpdate](https://docs.cohesity.com/docs/netbackup/11.3/125240132-173933763-0/v130875986-173933763), [Deployment policies](https://docs.cohesity.com/docs/netbackup/11.3/125240132-173933763-0/v130875998-173933763)

## See also

- [Policies and Lifecycle Policies](../policies-lifecycles/index.md)
- [Common Issues](../../troubleshooting/common-issues/index.md)
- [CLI Reference](../cli-reference/index.md)
