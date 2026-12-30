---
tags:
  - netbackup
  - troubleshooting
description: "Known problems in NetBackup 11.3 and what was fixed since 11.1 and 11.2: MongoDB, NBAC, VMware discovery, WORM and VxUpdate."
---
# NetBackup — Known Issues

<div class="kb-summary">
Problems that Cohesity has confirmed. Look here before an upgrade.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
a: "Your problem"
b: "In the first list?\nUse the way around"
c: "In the second list?\nUpgrade to 11.3"
a -> b
a -> c
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

These are the ones that many people meet. The full lists are in the [release notes](https://docs.cohesity.com/docs/netbackup/11.3/103228346-174078045-0) and on [SORT](https://sort.veritas.com/netbackup).

## Still There in 11.3

| Problem | What to do |
|---|---|
| **MongoDB Ops Manager: incremental backups can miss data, and no error is shown.** From 11.2 on, under some loads | **Use full backups and transaction log backups.** See [Cohesity's note](https://docs.cohesity.com/docs/netbackup/11.3/103228346-174078045-0/v173814164-174078045) |
| MongoDB Ops Manager backups don't work in FIPS mode | See [the note](https://docs.cohesity.com/docs/netbackup/11.3/167996996-174078557-0/v168532711-174078557) |
| The upgrade fails if NBAC is set up | Move to [roles](../security/access-control/index.md) before the upgrade |
| Independent disks of virtual machines aren't in the backup | It can't work with snapshots. Change the disk mode, or use a client in the machine |

## Fixed in 11.3

| Seen in | Problem |
|---|---|
| 11.2.0.1 | In the web UI, the list of destination clients showed only the same operating system |
| 11.2.0.1 | Clean-up and replication failed with status 88, because of a WORM lock |
| 11.2.0.1 | Emails about failed jobs left out duplication jobs |
| 11.1.0.2 | The window about multifactor came again and again |
| 11.1.0.2 | **Deactivating a policy in the web UI also deleted its keywords** |
| 11.1.0.2 | A PostgreSQL policy could back up only one client |
| 11.1 | Discovery of a vCenter showed *Failed* |
| 11.1 | Accelerated NDMP backups failed with status 13, for owner numbers above 65535 |
| 11.1 | VxUpdate from 9.1.0.1 didn't replace the program `nbbsdtar` on Linux |
| 10.4.0.1 | **A full backup could expire while other backups still needed it**, if a replicated copy had a longer keep time |

Sources: [earlier hotfixes in 11.3](https://docs.cohesity.com/docs/netbackup/11.3/81225970-170177351-0/v174201202-170177351), [other fixes in 11.3](https://docs.cohesity.com/docs/netbackup/11.3/81225970-170177351-0/v174201206-170177351).

## Your Problem Isn't Here

1. Look in [Common Issues](common-issues/index.md)
2. Search the [support portal](https://support.cohesity.com/) for the status code **and** the exact text
3. [Open a case](escalation/index.md)

**After an upgrade,** check whether your old hotfixes are part of the new version. If not, ask support for a new one first.
