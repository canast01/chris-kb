---
tags:
  - operations
  - veeam
description: "Back up file shares, object storage, physical and cloud machines, and Oracle, SAP HANA and SQL Server databases with Veeam agents and plug-ins."
---
# Veeam — NAS, Agents and Plug-ins

<div class="kb-summary">
How to back up what isn't a virtual machine: file shares, physical servers, cloud machines and big databases.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
n: "File share or\nobject storage"
p: "Physical or\ncloud machine"
d: "Oracle, SAP HANA,\nSQL Server, Db2"
x: "Backup proxy and\ncache repository"
a: "Veeam Agent"
i: "Veeam Plug-in"
r: "Backup\nrepository"
n -> x -> r
p -> a -> r
d -> i -> r
```

!!! note "What was checked"
    The facts come from Veeam's guides, read in December 2026. **Nothing was run on a real Veeam server.** Each section links to its source. Try everything on a test system first.

## Before you begin

- **Access:** Backup Administrator, and an account on the share, machine or database
- **Changes:** an agent or plug-in installs software on the protected machine. Agree on a time with its owner
- **License:** check that you have enough. See **main menu > License**

## Choose the Right Way

| You want to protect | Use |
|---|---|
| Files on a NAS, SMB or NFS share | File backup job |
| Data in S3 or Azure Blob | Object storage backup job |
| A physical server or laptop | Veeam Agent |
| A cloud machine, from inside | Veeam Agent, installed by Veeam |
| A database that the database team manages itself | Plug-in for that database |
| A database in a VM that you manage | Normal VM job with application-aware processing |

A plug-in saves only the database. To protect the server too, also use a VM job or an agent.

## File Shares and Object Storage

| Part | What it does |
|---|---|
| Backup proxy | Lists the files and reads what changed |
| Cache repository | Remembers the last state, so that only changes are read. **Put it close to the proxy, best on the same machine** |
| Backup repository | Keeps the newest versions |
| Archive repository | Optional. Keeps old versions on cheaper storage |
| Secondary repository | Optional. A full second copy, with its own retention and encryption |

**One backup:**

1. The proxy lists all files and makes a tree of checksums
2. The cache repository compares it with the tree from the last run
3. The proxy reads only the changed data, and writes it in files of 64 MB
4. Old versions are deleted. If you use an archive repository, they move there

**Good to know:**

- **The archive is off at first.** Without it, versions are deleted when they get too old
- A deduplication appliance can't be the cache repository
- GFS works here without extra full backups. It isn't used for copied backups
- **On immutable object storage, run the job once a day at most.** More runs can use far too much space. Veeam also adds up to 10 days to the lock time
- The planned health check runs on the last **Friday** of the month
- Veeam Cloud Connect can't store these backups

**Restore choices:** open the share at once from the backup (*instant recovery*), restore all of it, roll back only changed files, or restore single files.

Source: [How it works](https://helpcenter.veeam.com/docs/vbr/userguide/unstructured_data_backup_hiw.html), [Parts](https://helpcenter.veeam.com/docs/vbr/userguide/unstructured_data_backup_infrastructure.html), [GFS](https://helpcenter.veeam.com/docs/vbr/userguide/unstructured_data_backup_gfs.html), [Immutable storage](https://helpcenter.veeam.com/docs/vbr/userguide/unstructured_data_backup_in_immutable_repo.html), [Health check](https://helpcenter.veeam.com/docs/vbr/userguide/unstructured_data_backup_health_check.html), [Restore](https://helpcenter.veeam.com/docs/vbr/userguide/file_share_data_recovery.html)

## Physical and Cloud Machines

Put the machines into a **protection group**. Veeam then finds them and installs the agent.

| System | How the agent gets there |
|---|---|
| Windows, Linux, AIX, Solaris | By Veeam, or by hand |
| Mac | **Only by hand** |
| Amazon EC2, Azure VM | By Veeam, through a *distribution repository* in the same cloud |

The *distribution server* sends out the setup files. At first, that's the backup server. In a big site, use another server.

**Job or policy?**

| | Backup job | Backup policy |
|---|---|---|
| Runs on | The backup server | The machine itself |
| Good for | Servers and clusters that are always connected | Laptops and workstations |
| Target | Backup or cloud repository | Also a local disk or a network folder |

- **One machine can't be in a job and in a policy at the same time**
- Machines with an agent that was installed before can only use policies
- Mac only works with policies
- Backups of a cloud machine must stay in object storage of the same cloud

Source: [Agent parts](https://helpcenter.veeam.com/docs/vbr/userguide/agents_infrastructure.html), [Jobs and policies](https://helpcenter.veeam.com/docs/vbr/userguide/agents_job_mode.html)

## Databases with a Plug-in

The plug-in connects the database's **own** backup tool to a Veeam repository.

| Plug-in | Works with |
|---|---|
| Oracle RMAN | Oracle Recovery Manager |
| SAP HANA | SAP *backint* |
| Microsoft SQL Server | SQL Server Management Studio, and SQL Agent jobs for the schedule |
| IBM Db2 | Db2's own backup and restore |

There are also plug-ins for SAP on Oracle and SAP MaxDB.

**Two ways to run them:**

- **By the database team:** they start and plan the backup with their own tools. With SQL Server, the job is visible in the Veeam console, but **you can't start or edit it there**
- **Managed by Veeam:** Veeam installs the plug-in and controls it with an *application backup policy*. This works for Oracle RMAN, SAP HANA, SAP on Oracle and SQL Server

**Good to know:**

- With a managed plug-in, short-term retention counts days. GFS works for RMAN, SAP HANA and SQL Server, but **not for SAP on Oracle**
- For a second copy, use a backup copy job in *immediate* mode
- **Restore by someone else:** the Backup Administrator can make a *recovery token*. With it, a database administrator gets access to that one backup
- Protected servers use up licenses. See **main menu > License > Instances**

Source: [Managed plug-ins](https://helpcenter.veeam.com/docs/vbr/userguide/plugins_managed_overview.html), [Oracle RMAN](https://helpcenter.veeam.com/docs/vbr/userguide/rman_plugin.html), [SAP HANA](https://helpcenter.veeam.com/docs/vbr/userguide/sap_hana_plugin.html), [SQL Server](https://helpcenter.veeam.com/docs/vbr/userguide/data_backup_mssql_plugin.html), [Db2](https://helpcenter.veeam.com/docs/vbr/userguide/db2_about.html), [GFS](https://helpcenter.veeam.com/docs/vbr/userguide/plugins_managed_retention_gfs.html), [Licenses](https://helpcenter.veeam.com/docs/vbr/userguide/plugins_managed_licensing.html)

## See also

- [Backup Methods and Job Settings](../backup-methods/index.md)
- [Backup and Restore](../backup-restore/index.md)
- [Integrations](../../architecture/integrations/index.md)
