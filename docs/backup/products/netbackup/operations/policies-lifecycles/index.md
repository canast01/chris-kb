---
tags:
  - netbackup
  - operations
description: "Plan NetBackup policies: backup types, checkpoints, data streams, Accelerator, storage lifecycle policies, retention types and replication to a second site."
---
# NetBackup — Policies and Lifecycle Policies

<div class="kb-summary">
What a backup policy decides, and how a storage lifecycle policy makes the extra copies.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
p: "Policy:\nwho, what, when"
b: "First copy\non disk"
d: "Second copy\nin the same domain"
r: "Copy in\nanother domain"
p -> b: "backup job"
b -> d: "duplication job"
b -> r: "replication job"
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, read in December 2026. **Nothing was run on a real NetBackup server.** Each section links to its source. Try everything on a test system first.

## Before you begin

- **Access:** the RBAC Administrator role, or a role with policy permissions
- **Changes:** NetBackup waits 10 minutes by default before it uses a changed policy
- **Names:** replace anything in `<angle_brackets>` with your own values
- **Paths:** commands are for Linux, in `/usr/openv/netbackup/bin/admincmd/`. On Windows, they are in `install_path\NetBackup\bin\admincmd\`

## Policy or Protection Plan?

| | Policy | Protection plan |
|---|---|---|
| Who uses it | The backup administrator | The owner of the machines, who *subscribes* them |
| You set | Clients, files, schedules and storage | Schedules, storage and options, once for many machines |
| Behind it | Nothing | NetBackup makes a policy and a lifecycle policy by itself |

**Don't change the automatic ones from the command line.** The web UI only shows them. Their name is the plan's name plus a long ID.

Source: [Create a protection plan](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v130721947-173916263), [Automanaged policies](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v131933261-173916263)

## Group Your Clients

Put clients in one policy only if they share all of these:

- the same policy type, such as Standard or MS-Windows
- the same storage and the same keep time
- the same time window

Give a big file server its own policy. Then it doesn't hold up the small machines.

Source: [Planning for policies](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v42408605-173916263)

## Backup Types

| Type | What it saves | To restore everything, you need |
|---|---|---|
| Full | All the data | The full |
| Differential incremental | Changes since the last full **or** incremental | The full and every differential after it |
| Cumulative incremental | Changes since the last **full** | The full and the newest cumulative |

Differentials are smaller. Cumulatives make the restore simpler. The last column follows from the definitions.

Source: [Total amount of data to back up](https://docs.cohesity.com/docs/netbackup/11.3/24437881-174078088-0/v41341692-174078088)

## Synthetic Fulls

A **synthetic full** is built from backups that you already have. The client isn't read again.

On a deduplication pool (MSDP), the storage server builds it on the disk. No data crosses the network. This is called *optimized synthetic backup*.

- **It must stay in one pool.** The target pool must be the one with the source backups
- **No storage unit groups** as the target
- If it can't work that way, NetBackup makes a normal synthetic backup, which moves more data
- **Checkpoints don't work** with synthetic backups

Source: [MSDP optimized synthetic backups](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v95643374-173135000), [Checkpoints](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v41274376-173916263)

## Accelerator

Accelerator keeps a list of what changed (the *track log*, or VMware's own change tracking). A full backup then sends only the changes.

The job details show if it works:

| Message | Meaning |
|---|---|
| `optimization 0.0%` | Everything was sent. **Normal for the first backup** |
| `optimization 98.7%` | Only a small part was sent |

**Accelerator forced rescan** reads everything again. For VMware, you normally don't need such a schedule. Use it if there is a known problem with VMware's change tracking.

**These changes make the old track log useless:** new backup selections, a new policy name, or another storage or primary server. You can then delete the old log.

Source: [Job messages](https://docs.cohesity.com/docs/netbackup/11.3/166027891-174067130-0/v77418376-174067130), [Forced rescan](https://docs.cohesity.com/docs/netbackup/11.3/166027891-174067130-0/v77418696-174067130), [Track logs](https://docs.cohesity.com/docs/netbackup/11.3/156989604-174067148-0/v157043954-174067148)

## Checkpoints

With checkpoints, a failed backup goes on from the last checkpoint. Without them, it starts again.

- Turn on **Take checkpoints every __ minutes**. The default is 15 minutes
- They work for the policy types **Standard**, **MS-Windows** and **NAS-Data-Protection**
- A checkpoint is only made between two files. **One huge file starts again from its beginning**
- They don't work for Windows network paths (UNC), the system state or raw disk images
- Restores make a checkpoint each minute, by themselves

Source: [Checkpoints](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v41274376-173916263), [Checkpoints for restores](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v41274448-173916263)

## More Than One Stream

**Allow multiple data streams** splits one client into several jobs.

*Dynamic multi-streaming* shares the files between the streams while they run, so no stream sits idle. It is for Standard policies:

- NetBackup 11.2 or later on the primary server, the media server and the client
- The client runs RHEL 9
- 1 to 40 streams for each selection. The default is 4
- **It doesn't work with** synthetic schedules, multiplexing, true image restore, `ALL_LOCAL_DRIVES` or Bare Metal Restore

!!! tip "More streams, but no more speed?"
    **Maximum jobs per client** is **1** by default. Raise it in **Hosts > Host properties > Global attributes**, or the streams run one after the other.

Source: [Dynamic multi-streaming](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v172473415-173916263), [Settings](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v172473473-173916263), [Global attributes](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v40147083-173916263)

## True Image Restore

A normal restore can bring back files that someone had deleted before the backup. **Collect true image restore information** prevents that: the folder comes back as it was at that moment.

Source: [Policy attributes for NAS](https://docs.cohesity.com/docs/netbackup/11.3/156989604-174067148-0/v167186438-174067148)

## Lifecycle Policies

A **storage lifecycle policy (SLP)** is a list of copies to make, and how long to keep each. You choose it as the *Policy storage* in a policy.

| Operation | What it does | Rule |
|---|---|---|
| Backup | The first copy | Always first in the list. At most four, all on the same media server |
| Snapshot, Backup From Snapshot | A snapshot, then a real backup from it | The backup needs a snapshot above it |
| Duplication | Another copy in the same domain | Comes after a backup or another duplication |
| Replication | A copy in another domain | Comes after a backup |
| Import | Takes in a replicated copy | First in the list, on the target side |

**The keep time in the SLP counts.** The one in the policy's schedule isn't used.

Source: [Backup operation](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v62429103-173916263), [Duplication](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v62429132-173916263), [Replication](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v62429186-173916263), [Import](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v62429153-173916263)

## Make a Lifecycle Policy

1. **Storage > Storage lifecycle policies > Add**
2. Type a name. **You can't change it later**
3. Add the **Backup** operation, with its storage and keep time
4. Select it, then **Add child** for the second copy
5. On the **Window** tab, choose when the second copy may run
6. **Create**
7. Click **Check for conflicts with backup policies**
8. In the policy, choose this SLP as the **Policy storage**

Source: [Create a lifecycle policy](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v42387615-173916263), [Validation report](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v55473890-173916263)

## How Long Each Copy Stays

| Retention type | The copy goes away |
|---|---|
| Fixed | After the time that you set, and when its child copies exist |
| Expire after copy | As soon as its child copies exist |
| Capacity managed | When the disk needs the space |
| Target retention | On the date that came with the copy from the other domain |

**The time always starts at the original backup.** A second copy that was made two days late isn't kept two days longer.

!!! warning "Don't use Expire after copy with Accelerator or synthetic backups"
    Both need the last backup to build the next one. If it expires while the new one runs, **the new backup fails**.

Source: [Retention types](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v61354723-173916263), [Fixed](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v62318163-173916263), [Expire after copy](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v62318158-173916263), [Capacity managed](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/id-SF780192812-173916263)

## Is the Second Copy Really There?

A green backup job tells you only about the **first** copy. The others are made later, by their own jobs.

```bash
/usr/openv/netbackup/bin/admincmd/nbstlutil list -image_incomplete -U
```

This lists the backups whose copies aren't finished. Some are normal. **A list that grows each day isn't.**

| Default | Value |
|---|---|
| NetBackup looks for new work | Every 5 minutes |
| Smallest duplication job | 8 GB |
| A small job starts anyway after | 30 minutes |
| Largest duplication job | 100 GB |
| A copy that failed several times is tried again | Every 2 hours |

Change them in **Hosts > Host properties > SLP settings**.

Source: [SLP settings](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v84182756-173916263), [nbstlutil](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v42387195-173916263)

## Pause the Copies

For example, while a tape library is being repaired:

```bash
# Pause
/usr/openv/netbackup/bin/admincmd/nbstlutil inactive -lifecycle <slp_name>
# Go on
/usr/openv/netbackup/bin/admincmd/nbstlutil active -lifecycle <slp_name>
```

It doesn't stop jobs that already run or wait. Use the Activity monitor for those.

!!! danger "`nbstlutil cancel` gives up the copies"
    NetBackup then treats the backup as finished, and **never makes the missing copies**. Without a policy name, it does this for **all** lifecycle policies. To wait, use `inactive`.

Source: [nbstlutil](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v42387195-173916263), [Command](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14671124-173888470)

## Send Copies to Another Site

**Auto Image Replication (A.I.R.)** copies backups to another NetBackup domain, with its own primary server. If the first site is lost, the second one already knows the backups.

You need two lifecycle policies:

| | Source domain | Target domain |
|---|---|---|
| First operation | Backup | Import |
| Then | Replication | At least one copy with **Target retention** |
| Storage | An exact storage unit, not *Any Available* | The same kind of storage |
| Data classification | Must match | Must match |

If you send to **all** targets, NetBackup makes the import policy by itself. If you send to **one** target, make the import policy first.

- **It doesn't support synthetic backups**
- The source copy can't be in a storage unit group
- Set the clocks of both primary servers to the same time
- A copy that waits for its import for more than 24 hours shows in the *Problems* report

Source: [About A.I.R.](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/AIR-173916263), [Policies you need](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v47608990-173916263), [Import confirmation](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v127698980-173916263)

## Storage Unit Groups

| Selection | How NetBackup picks |
|---|---|
| Prioritized (default) | The first free one in the list |
| Failover | The first one. If it's busy, the job **waits** |
| Round robin | The one that wasn't used for the longest time |
| Media server load balancing | The least busy media server |

Source: [Selection criteria](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v170194247-173916263)

## See also

- [Jobs and Backup Images](../jobs-images/index.md)
- [Tuning](../tuning/index.md)
- [Procedures](../procedures/index.md)
- [Design Standards](../../architecture/design-standards/index.md)
