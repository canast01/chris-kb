---
tags:
  - commvault
  - operations
description: "Set up Commvault backup plans: schedules, log backups, windows, retention, long-term copies, snapshot copies, and why a green SLA can still hide a gap."
---
# Commvault — Plans

<div class="kb-summary">
How to choose schedules and retention in a plan, and how to check that the plan does what you think.

*Applies to: Commvault 11.44 LTS*
</div>

```d2
direction: right
w: "Server,\nmachine or\ndatabase"
p: "Plan"
s: "When?\nSchedule and\nwindow"
c: "Where?\nCopy 1, copy 2"
r: "How long?\nRetention"
w -> p
p -> s
p -> c
p -> r
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, read in December 2026. **Nothing was run on a real CommCell.** Each section links to its source. Try everything on a test system first.

## Before you begin

- **Access:** the rights *Create Plan*, *Edit Plan*, *Delete Plan* or *Use Plan*, for the task that you do
- **Changes:** **a change in a plan changes everything that uses it.** Shorter retention can delete old backups at the next cleaning
- **Names:** replace anything in `<angle_brackets>` with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

What a plan is: [How It Works](../../architecture/how-it-works/index.md#plans). How many you need: [Design Standards](../../architecture/design-standards/index.md#plans).

## Kinds of Plans

| Plan | For |
|---|---|
| **Backup plan** | Servers, virtual machines, databases, snapshots |
| **Laptop plan** | Laptops of users |
| **Microsoft 365 plan** | Exchange Online, OneDrive, SharePoint and Teams. Some menus still say *Office 365* |
| **Exchange plan** | Exchange mailboxes, with the older Exchange agent |
| **Data classification plan** | Finding sensitive data |

A **base plan** is a template for other plans. You can't delete it while other plans come from it.

Source: [Plan types and rights](https://documentation.commvault.com/11.44/software/plans_for_protecting_archiving_and_classifying_data.html), [Delete a plan](https://documentation.commvault.com/11.44/software/deleting_backup_plan.html)

## Make a Plan

1. **Manage > Plans > Create plan > Backup**. One newer guide calls the menu **Policy > Plans**
2. Give it a name
3. Add the storage for the first copy
4. Set the schedule and the retention
5. **Save**
6. Add one test server, run a backup, and restore a file
7. Only then add the others

**Snapshot copy:** add it later, when normal backups work. Commvault advises this too.

Source: [Create a backup plan](https://documentation.commvault.com/11.44/software/understand_and_create_backup_plans.html)

## Schedules

The time between two backups is the **RPO**: how much work you can lose.

| What | By default |
|---|---|
| Incremental backup | Each day at 21:00, in the time zone of the client |
| Databases | The incremental schedule becomes a **full** backup every 7 days |
| SQL Server | The incremental schedule makes a **differential** backup, and a full one every 7 days |
| Synthetic full | Commvault plans it by itself, from the retention rules |

!!! danger "SQL Server: an incremental schedule doesn't back up the logs"
    It makes differential backups only. **Add a schedule for transaction logs to the plan.** Without it, you can't restore to a point between two backups, and the log can fill the disk.

**A plan with no schedule** is allowed. Then backups run only when someone starts them.

Source: [RPO settings](https://documentation.commvault.com/11.44/software/configurations_for_rpo.html), [SQL Server](https://documentation.commvault.com/11.44/software/microsoft_sql_server.html)

## Log Backups Without the CommServe

New plans have **Serverless log backups** turned on. The database server sends its logs to the storage, even while the CommServe is down.

| Setting | Meaning |
|---|---|
| **Runs every** | How often logs go to the storage. It can be as low as 5 minutes |
| **Commit every** | How often Commvault writes this down as a job |

**Good to know:**

- **Backup windows don't apply to these log backups.** They also run in the time that you blocked
- These jobs show a size of **0** in the job list. That's normal
- All clients need indexing, except those with the SQL Server agent
- **PostgreSQL:** it **replaces** your `archive_command`. If you have your own, read the guide first. Live Sync replication doesn't work with it
- **MySQL:** only for traditional backups, and it needs an extra setting. MySQL Cluster and proxy backups can't use it

It works for DB2, Informix, SQL Server, MySQL, PostgreSQL, Oracle, Oracle RAC and SAP HANA.

Source: [RPO settings](https://documentation.commvault.com/11.44/software/configurations_for_rpo.html), [Serverless log backups](https://documentation.commvault.com/11.44/software/serverless_log_backups.html)

## Backup Windows

A plan has two windows: one for incremental and differential backups, and one for full backups. Outside the window, no new job of that kind starts.

For days when nothing should run, use a [blackout window](https://documentation.commvault.com/11.44/software/creating_blackout_window.html).

Source: [RPO settings](https://documentation.commvault.com/11.44/software/configurations_for_rpo.html)

## Retention

By default, a backup must be old enough in **days**, and there must be enough newer **cycles**. See [When Data Disappears](../../architecture/how-it-works/index.md#when-data-disappears).

**Days only** is an option, and it's off by default. It's easier to understand, but **a job is deleted when its days are over, even if no newer backup exists.** So watch failed backups closely if you turn it on. It works for file systems, virtual machines, laptops and big data apps, **not for most databases**.

You can't browse or restore deleted jobs. They still show for a time as *Pending Consolidation*.

Source: [Days-based retention](https://documentation.commvault.com/11.44/software/days_based_retention.html), [Data aging](https://documentation.commvault.com/11.44/software/data_aging.html)

## Keep Some Backups Longer

**Extended retention** keeps some full backups longer than the others. You can add three rules. An example:

| Full backup | Keep |
|---|---|
| Each week | 30 days |
| Each month | 90 days |
| Each year | 365 days |

1. **Manage > Plans**, and open the plan
2. Open the copy. The tab is called **Backup destinations** or **Storage policies**
3. In **Retention rules**, choose **Edit**, and turn on **Extended retention rules**
4. **Add** a rule: the kind of full backup, and the number of days
5. **Save**

**Good to know:**

- The **start time** counts. A job that starts on August 31 at 23:55 is the last full backup of August
- It keeps data on **the same storage**. For years of retention, Commvault advises a second copy, because a broken disk takes all of them
- **It doesn't work on locked storage with deduplication.** Make a storage pool and a copy for each retention time

Source: [Extended retention rules](https://documentation.commvault.com/11.44/software/extended_retention_rules.html), [Set it up](https://documentation.commvault.com/11.44/software/setting_up_extended_retention_rules.html), [Retention and locked storage](https://documentation.commvault.com/11.44/software/configuring_retention_rules.html)

## Keep One Job

For a legal case, or before a big change:

1. **Manage > Plans**, open the plan, then **Storage policies**
2. Menu of the copy, **View jobs**
3. Menu of the job, **Retain job**. Choose **Infinite**, or a time
4. Check the column **Retain until**

**Write down who asked for it.** With *Infinite*, the job stays until someone changes it.

**Delete job** is in the same menu. It asks you to type `Delete`.

Source: [Manage jobs from a plan](https://documentation.commvault.com/11.44/software/managing_jobs_from_backup_plans.html)

## Snapshot Copies

A snapshot copy uses the snapshots of the storage array or the cloud.

| Type | Meaning |
|---|---|
| **Vault/Replica** | A second set of snapshots, with its own retention |
| **Mirror** | NetApp only: the target always looks like the source |

- **A mirror isn't a backup of its own.** It copies the complete content of the source volume, mistakes too
- Retention goes by time, or by the number of snapshots
- With a compliance lock on the storage, you can't make the retention shorter later
- A plan that comes from another plan, with its own settings, **doesn't get** the vault, replica or mirror copies

Source: [Add a snapshot copy](https://documentation.commvault.com/11.44/software/adding_snapshot_copy_to_plan.html), [Plans from other plans](https://documentation.commvault.com/11.44/software/derived_plans_and_region_based_plans_with_snapshot_copies.html)

## Use Another Plan for a Server

1. **Protect > Files**, then the **Files** tab
2. Menu of the server, **Manage plan**
3. Choose the plan, and **Save**
4. Run a backup, and look at the job

Source: [Change the plan of a server](https://documentation.commvault.com/11.44/software/associating_server_with_server_backup_plan.html)

## Does the SLA Tell the Truth?

The **SLA report** shows how many servers had a good backup in the last days. It's useful, but some gaps don't show:

| What the report does | Why it matters |
|---|---|
| New servers don't count at first | A new server without any backup makes no red mark |
| Servers with backups turned off don't count | Someone turned it off for a change, and forgot |
| Servers with *Exclude from SLA* don't count | Look at this list each month |
| SQL Server: only full and differential backups count | **Failed log backups don't show** |
| Microsoft 365 counts as good from 90 % | Up to 10 % can be missing |

A snapshot counts only when its backup copy is done.

**Each month:** compare the list of servers in Commvault with your own inventory. Commvault can't report a server that it doesn't know.

Source: [SLA report](https://documentation.commvault.com/11.44/software/sla_report.html), [Exclude a server](https://documentation.commvault.com/11.44/software/excluding_servers_from_sla_report_on_command_center.html)

## See also

- [Procedures](../procedures/index.md)
- [Workloads](../workloads/index.md)
- [Locked copies](../../security/hardening/index.md#locked-copies)
- [Learning Path and courses](../../learning-path/exam-map.md)
