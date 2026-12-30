---
tags:
  - netbackup
  - security
description: "Find an attack in NetBackup backups with anomaly detection and malware scans, lock backups with WORM storage, and keep a copy in an isolated environment."
---
# NetBackup — Detection, Locked Backups and Isolation

<div class="kb-summary">
Find an attack, keep backups that nobody can delete, and restore only clean files.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
a: "Anomaly detection:\nsomething is unusual"
m: "Malware scan:\nis it infected?"
r: "Restore\nclean files"
w: "Locked copy"
i: "Isolated copy"
a -> m -> r
w -> r
i -> r
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, read in December 2026. **Nothing was run on a real NetBackup server.** Each section links to its source. Try everything on a test system first.

## Before you begin

- **Access:** the RBAC Administrator role. For locked storage, the `msdpadm` user, or an appliance administrator
- **Changes:** looking and scanning don't change a backup. **Lock times can't be made shorter in compliance mode**
- **Names:** replace anything in `<angle_brackets>` with your own values
- **Paths:** commands are for Linux, in `/usr/openv/netbackup/bin/admincmd/`. On Windows, they are in `install_path\NetBackup\bin\admincmd\`

## Anomaly Detection

NetBackup compares each backup with the earlier ones. It looks at:

- the size of the backup, and the number of files
- how much data was sent
- the deduplication rate
- how long the job took

**Example:** a client normally has 1 GB of new data each day. Today it has 10 GB. NetBackup reports an anomaly. A higher score means a bigger difference.

Look at **Detection and reporting > Anomaly detection > Backup anomalies**.

!!! warning "Zero anomalies can mean that it doesn't run"
    The number 0 appears if nothing was found, **and also if the service is stopped**.

Source: [Backup anomaly detection](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v149390998-173916263), [How it works](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v149894763-174078201), [View anomalies](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v149894961-173916263)

## Check What Is Watched

**Detection and reporting > Anomaly detection > Anomaly detection settings > Backup anomaly detection settings**

| Setting | What is watched |
|---|---|
| Enable only for unstructured data | Only Standard, MS-Windows, NAS-Data-Protection and universal shares. **The default for a new 10.4 installation** |
| Enable | All policy types, except those that you exclude |
| Disable | Nothing |

**With the first setting, VMware and database backups aren't watched.** Decide if that is what you want.

If the primary server gets too busy, a media server can do this work.

Source: [Settings](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v152007140-174078201), [On a media server](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v149406353-174078201)

## When You Get an Anomaly

1. Open it, and compare the value with the usual range
2. Ask the owner of the system. A big import or a new application looks the same
3. **Not sure? Scan the backup for malware**, and keep the older backups
4. Normal after all? Report it as a false positive

NetBackup also reports *system anomalies*: unusual actions in NetBackup itself, and damaged SQL Server or Oracle databases.

Source: [System anomalies](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v162060685-173916263), [Types](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v162560989-174078201)

## Scan for Malware

The scan runs on a separate **scan host**. The backup must be of a supported type, and must have an *instant access* copy.

**Once:** **Detection and reporting > Malware detection > Malware detection settings > Manage malware scanner host pools > Add**. Give the pool a name, a scanner, a host type and a share type. Then add the hosts.

**Each time:**

1. **Detection and reporting > Malware detection > Scan for malware**
2. Search by backup images, policy type or workload type
3. Choose the client, the dates and the scan host pool
4. Start the scan, and look at the result

Up to 50 scans run at the same time. The others wait.

Source: [Host pool](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v152100721-174078201), [Perform a scan](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v152075751-174078201), [How the scan works](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v168541062-174078201)

## Restore Only Clean Files

**Recovery > Regular recovery > Start recovery**. Two options matter:

| Option | What it does |
|---|---|
| Scan for malware before recovery | Scans the selected backups first. Needs a scan host pool. Not for Hyper-V |
| Allow the selection of images that are malware-affected | Shows infected backups too. **Leave it off**, unless you know why you need it |

You can't use both together.

From the command line, `bpcleanrestore` skips infected files and restores the rest. **Without dates, it looks only at the last 24 hours.**

Source: [Affected images](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v152075890-173916263), [Scan before recovery](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v161889538-174078201), [bpcleanrestore](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v152270274-173888470)

## Locked Backups

On **WORM storage**, a backup can't be changed or deleted until its lock ends.

| Mode | Who can remove the lock early |
|---|---|
| Compliance | **Nobody.** You can only make the time longer |
| Enterprise | Only the MSDP security administrator |

Test with enterprise mode first. Cohesity suggests this too.

**Set it up, in this order:**

1. On the storage: turn on WORM, and set the shortest and the longest lock time
2. In NetBackup: a disk pool with these volumes
3. A storage unit with **Use WORM** on
4. A policy that uses this storage unit

**Only new backups are locked.** Backups from before the change stay as they are.

Look at the settings in the deduplication shell of the storage server:

```text
setting WORM status
retention policy list
```

Source: [WORM storage](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v143250065-173135000), [Steps](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v141703956-174078201), [Change the times](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v156581634-173135000), [Images with a lock](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v156581657-173135000)

## Remove a Locked Backup

This is possible **only in enterprise mode**.

!!! danger "This deletes a protected backup"
    You can't undo it. First ask why the backup must go. **An attacker would ask you for exactly this.** Turn on [approval by a second person](../access-control/index.md#two-people-for-dangerous-steps) for it.

1. Check the mode. In compliance mode, stop here
2. Find the backup ID and the copy number with `retention policy list`
3. In the deduplication shell, remove the lock from this one backup:

    ```text
    retention policy disable backup_id="<backup_id>" copynumber=<number>
    ```

4. On the primary server, expire this copy. NetBackup asks you to confirm:

    ```bash
    /usr/openv/netbackup/bin/admincmd/bpexpdate -backupid <backup_id> -d 0 -copy <number> -try_expire_worm_copy
    ```

If the lock is still there, you get a WORM lock error and nothing is deleted.

Source: [Remove a lock](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v156581657-173135000), [Delete the image](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v142580887-174078201), [bpexpdate](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14661605-173888470)

## An Isolated Copy

An **isolated recovery environment (IRE)** is a second NetBackup domain, cut off from the production network.

**The isolated side opens the connection and fetches the copies.** Production can't reach in. An attacker in production can't either.

You need:

- a second primary server, inside the isolated network
- storage with MSDP or WORM there. For a normal media server, NetBackup 10.1 or later
- a [lifecycle policy with replication](../../operations/policies-lifecycles/index.md#send-copies-to-another-site) in production

**The steps in the web UI:**

1. Set the allowed subnets. Include the isolated primary server, its media servers and its DNS server
2. Add the *reverse connection* to the production storage server
3. Set the schedule for this connection
4. Add the replication to the lifecycle policy

!!! warning "By default, the connection is allowed all day, every day"
    Step 3 is called optional. **Do it anyway.** Without it, the reverse connection is open 24 hours a day, 7 days a week.

Source: [Requirements](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v160533602-173135000), [Web UI](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v162002320-173135000), [WORM server](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v155628796-173135000), [Schedule](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v162008155-173135000)

## Test It Twice a Year

- [ ] Scan one backup, and check that the result appears
- [ ] Try to delete a locked test backup. It must fail
- [ ] Restore one system from the isolated copy, **without** help from the production network
- [ ] Check that the passwords and keys for the isolated side aren't stored only in production

## See also

- [Hardening](../hardening/index.md)
- [Restore After an Attack](../../operations/backup-restore/index.md#restore-after-an-attack)
- [Access Control](../access-control/index.md)
