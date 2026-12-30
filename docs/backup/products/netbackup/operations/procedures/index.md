---
tags:
  - netbackup
  - operations
description: "Common NetBackup tasks: policies, clients, jobs, storage, copies, holds, media servers, services, passwords and planned maintenance."
---
# NetBackup — Procedures

<div class="kb-summary">
How to do the common tasks, one by one.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
a: "Look at\nthe state"
b: "Change\none thing"
c: "Test it"
d: "Write it down"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a NetBackup role with the right to change the thing. Root for the services
- **Changes:** **most tasks here change something.** A task that can lose data has its own warning
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

## Policies

**Make one:** **Protection > Policies > Add**. The steps are in [Deploy](../../deploy/index.md#5-first-backup-and-restore).

**Pause one:** select it, then **Deactivate**. Now neither the schedule nor a manual backup works. **Activate** turns it on again. Write down why you paused it, or it stays off for months.

**Look at one from the command line:**

```bash
/usr/openv/netbackup/bin/admincmd/bppllist -allpolicies -U
/usr/openv/netbackup/bin/admincmd/bpplinfo <policy> -U
/usr/openv/netbackup/bin/admincmd/bpplclients <policy> -U
/usr/openv/netbackup/bin/admincmd/bpplsched <policy> -U
```

## Clients

**Add a client:** install the software, check the connection, then add the name to a policy. Start one manual backup.

**Remove a client:**

1. Take it out of all policies
2. Decide with its owner how long the old backups must stay
3. Remove the software
4. Keep the entry until the last backup has expired. You need it for a restore

**Give a client a new name:** its old backups stay under the old name. Plan it with [Cohesity's guide](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0).

## Jobs

In the **Activity monitor**, select the job:

| Button | What it does |
|---|---|
| Cancel | Stops the job. Its child jobs stop too |
| Suspend, Resume | Only for jobs with checkpoints |
| Restart | Starts it again, as a new job |
| Collect logs | Gathers logs for Cohesity support |

From the command line:

```bash
/usr/openv/netbackup/bin/admincmd/bpdbjobs -summary -U
/usr/openv/netbackup/bin/admincmd/bpdbjobs -cancel <job_id> -reason "<why>"
```

The first line reads. **The second stops a job.**

## Storage

**Add storage:** see [Deploy](../../deploy/index.md#3-media-server-and-storage).

**A disk pool is down:** find out why **before** you set it up again. See [Common Issues](../../troubleshooting/common-issues/index.md#status-2074-disk-volume-is-down).

**A pool is filling up:**

1. Look at the real use on the MSDP server. `df` shows wrong numbers for deduplication

    ```bash
    /usr/openv/pdde/pdcr/bin/crcontrol --dsstat
    ```

2. Look for copies that hang. Backups wait for their copy, and don't expire:

    ```bash
    /usr/openv/netbackup/bin/admincmd/nbstlutil report
    ```

3. Look for old holds: `nbholdutil -list -U`
4. Shorten the keep time for **new** backups, or add storage
5. Expire old backups only when their owner agrees

Space comes back **later**, after the queue runs. See [Storage full conditions](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v35829123-173135000).

## Expire a Backup

!!! danger "The backup is gone after this"
    Get a written yes from the owner of the data. Check that no law or court needs it.

**Catalog**, search for the backup, select it, then **Expire**. With [multiperson authorization](../../security/access-control/index.md#two-people-for-dangerous-steps), a second person must agree.

**Never delete the files on the storage by hand.** A backup on WORM storage can't be deleted before its time.

## Keep a Backup Longer

A **hold** stops a backup from expiring, for example for a court case or after an attack:

```bash
/usr/openv/netbackup/bin/admincmd/nbholdutil -create -holdname <case> -backupid <backup_id> -allcopy
/usr/openv/netbackup/bin/admincmd/nbholdutil -list -U
```

**Watch the space.** Held backups fill the storage. When the case is over, remove the hold with `-delete -holdname <case>`.

## Copies

| Task | How |
|---|---|
| See what waits | `nbstlutil report` |
| Pause the copies of one plan | `nbstlutil inactive -lifecycle <name>` |
| Go on | `nbstlutil active -lifecycle <name>` |
| Copy one backup by hand | **Catalog > Duplicate** |
| Check that a backup can be read | **Catalog > Verify** |

!!! warning "Don't use `nbstlutil cancel` to save time"
    NetBackup then counts the backup as done, and **never makes the missing copy**. See [the command](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v42387195-173916263).

## Media Servers

**Before maintenance:**

1. **Storage > Media servers**, menu of the server, **Deactivate**
2. Choose **Allow jobs to complete**. New jobs go to other servers
3. Wait until its status shows that it's off
4. Do the work, then **Activate**

More: [Deactivate a media server](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v174160435-173916263).

## Services

!!! warning "This stops all jobs on the server"
    On the primary server, it stops all backups and restores. Look for running jobs first.

| | Linux | Windows |
|---|---|---|
| Stop | `/usr/openv/netbackup/bin/bp.kill_all` | `install_path\NetBackup\bin\bpdown` |
| Start | `/usr/openv/netbackup/bin/bp.start_all` | `install_path\NetBackup\bin\bpup` |
| Look | `/usr/openv/netbackup/bin/bpps -x` | `install_path\NetBackup\bin\bpps` |

## Planned Work on the Primary Server

- [ ] The last catalog backup worked, and its files are on the share
- [ ] No restore is running
- [ ] Tell the owners that no backups run in this time
- [ ] Deactivate the policies, or work outside the start windows
- [ ] Stop the services, do the work, start them
- [ ] Sign in to the web UI, start one manual backup, activate the policies

## Passwords and Keys

| What | How |
|---|---|
| vCenter | **Workloads > VMware > VMware servers**, edit the server. Do it right after the change in vCenter |
| Your API key | Profile icon, **View my API key details > Reissue**. Update your scripts at once |
| Passphrase for disaster recovery | **Settings > Global security > Disaster recovery**. Then run a catalog backup. **Keep the old passphrase** as long as you keep old packages |

## See also

- [Policies and Lifecycle Policies](../policies-lifecycles/index.md)
- [Jobs and Backup Images](../jobs-images/index.md)
- [Backup and Restore](../backup-restore/index.md)
- [Health Checks](../health-checks/index.md)
- [CLI Reference](../cli-reference/index.md)
