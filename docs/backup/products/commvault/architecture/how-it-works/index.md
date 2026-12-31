---
tags:
  - architecture
  - commvault
description: "How Commvault works: CommServe, MediaAgents, plans, deduplication, access nodes for VMware, retention, copies, and high availability."
---
# Commvault — How It Works

<div class="kb-summary">
What each part does, and what happens to your data from the backup to the day it expires.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: down
cs: "CommServe\n(the boss)"
cl: "Server or\naccess node"
ma: "MediaAgent"
ddb: "Deduplication\ndatabase"
p: "Primary copy"
s: "Second copy,\nlocked"
cs -> cl: "starts the job"
cl -> ma: "data"
ma -> ddb: "is it new?"
ma -> p: "new blocks"
p -> s: "auxiliary copy"
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.


## The Parts

| Part | What it does |
|---|---|
| **CommServe** | Starts all jobs. Its SQL database holds all settings and the list of backups |
| **Command Center** | The web interface. The old program for administrators is called CommCell Console |
| **MediaAgent** | Moves data to the storage, and reads it back |
| **Client**, or server | A computer with Commvault software that is protected |
| **Access node** | Reads virtual machines from vCenter, so you need no software inside them |
| **CommCell** | All of these together |

**If the CommServe is gone,** the backups still exist, but no job starts. So its own [DR backup](../../operations/backup-restore/index.md#recover-the-commserve) is the most important one.

## What Happens in a Backup

1. The CommServe starts the job, because the plan says so
2. The client, or the access node, reads the data
3. It splits the data into blocks, and makes a short fingerprint of each
4. The MediaAgent looks in the deduplication database: is the block already there?
5. Only new blocks go to the storage
6. The CommServe writes down that the job is done
7. Later, an auxiliary copy job copies the data to the second storage

## Plans

A **plan** is one set of rules for many servers:

- **How often** to back up. Commvault calls this RPO
- **Where** the first copy goes, and the other copies
- **How long** to keep each copy

Change the plan, and it changes for **everything** that uses it. More: [Backup plans](https://documentation.commvault.com/11.44/software/understand_and_create_backup_plans.html).

Older setups use storage policies and schedule policies in the CommCell Console. Plans still use storage policies inside.

## Deduplication

The **deduplication database (DDB)** knows each block that is stored. It needs a very fast SSD on the MediaAgent.

- A DDB can be split into **partitions** on several MediaAgents. If one MediaAgent stops, the others go on
- Commvault backs it up by itself, with the *DDB Backup* subclient. **Don't delete that subclient**
- If the DDB is lost, you can still restore. New backups need the DDB
- **Sealing** starts a new DDB. After that, everything is stored again. It needs much free space

More: [DDB backup](https://documentation.commvault.com/11.44/commcell-console/deduplication_database_backup.html), [when a DDB fails](https://documentation.commvault.com/11.44/software/recovering_from_ddb_failures.html).

## VMware

The access node asks vCenter for a snapshot, reads the disks, and removes the snapshot. There are several ways to read:

| Way | It needs |
|---|---|
| SAN | The access node can see the storage volumes |
| HotAdd | The access node is a virtual machine that can reach the datastore |
| NAS | The access node can reach the NFS storage |
| NBD | Only the network. It always works, but it's slower |

Start with **automatic**. Use at least one access node for each site. More: [Plan for vSphere](https://documentation.commvault.com/11.44/software/plan_for_vmware_vsphere_protection.html).

## When Data Disappears

- A backup expires when its **days** are over. By default, there must also be enough newer full backups, called **cycles**
- The *Data Aging* job runs each day at 12:00. It marks old jobs
- The MediaAgent deletes the blocks later, when no other job needs them

So **free space doesn't come at once.** And if new full backups stop, old ones stay. That's good: you don't lose the last one. More: [Data aging](https://documentation.commvault.com/11.44/software/data_aging.html), [retention by days only](https://documentation.commvault.com/11.44/software/days_based_retention.html).

## When a Server Fails

| What fails | What helps |
|---|---|
| A MediaAgent | Several MediaAgents for the same storage |
| The Web Server | A second one |
| The CommServe | [LiveSync](https://documentation.commvault.com/11.44/software/commserve_livesync_for_high_availability_disaster_recovery.html): a second CommServe gets the databases all the time, and you switch over |
| Everything | The DR backup in another place |

**LiveSync doesn't replace the DR backup.** A mistake in the database is copied too.

## See also

- [Plans](../../operations/plans/index.md)
- [Ports](../ports.md)
- [Design Standards](../design-standards/index.md)
- [Deploy](../../deploy/index.md)
