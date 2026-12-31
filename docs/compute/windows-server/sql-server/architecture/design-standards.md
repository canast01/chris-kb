---
tags:
  - architecture
  - windows
  - sql-server
description: "Design SQL Server: choose high availability, an edition, disk layout, memory and tempdb settings."
---
# SQL Server — Design Standards

<div class="kb-summary">
How to choose high availability, an edition, disks, memory and tempdb settings for a new SQL Server.

*Applies to: SQL Server 2019 / 2022 / 2025 on Windows*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "What must\nsurvive?" {shape: diamond}
a: "Availability group"
f: "Failover cluster\ninstance"
l: "Log shipping"
q -> a: "chosen databases,\nown storage"
q -> f: "whole instance,\nshared storage"
q -> l: "a simple copy\nat another site"
```

## Before you begin

Agree on these with the application's owner first:

- How much data can you lose, and how long can it be down?
- Does it need a copy that people can read?
- Which SQL Server versions and editions does the application support?

High availability **isn't a backup**. A deleted row is deleted on every copy.

## High availability

| Choice | What it does | Know this first |
|---|---|---|
| Always On availability group | Copies chosen databases to other servers | Logins and Agent jobs aren't copied, except with a contained availability group |
| Failover cluster instance (FCI) | Moves the whole instance to another node | **One copy of the data**, on shared storage. If the storage fails, both nodes lose it |
| Log shipping | Restores log backups on another server | You switch over by hand, and can lose the newest changes |
| Database mirroring | Older way to copy one database | **Deprecated.** Don't use it for new systems |

Automatic failover needs a **synchronous** secondary that is synchronized, with automatic failover set on both replicas. See [how it works](how-it-works.md#always-on-availability-groups).

## Editions

| | Enterprise | Standard | Express |
|---|---|---|---|
| Availability groups | Full | Basic: **2 replicas and 1 database per group** | No |
| FCI nodes | 16 | 2 | No |
| CPU limit, 2025 | The operating system's limit | 4 sockets or 32 cores, whichever is less | 1 socket or 4 cores, whichever is less |
| CPU limit, 2022 | The operating system's limit | 4 sockets or **24** cores, whichever is less | 1 socket or 4 cores, whichever is less |
| Buffer pool memory, 2025 | The operating system's limit | 256 GB | 1,410 MB |
| Buffer pool memory, 2022 | The operating system's limit | **128 GB** | 1,410 MB |
| Database size | 524 PB | 524 PB | 50 GB in 2025, **10 GB** in 2022 |
| Online index rebuild | Yes | No | No |
| SQL Server Agent | Yes | Yes | No |

**Developer** editions are free and **not for production**. SQL Server 2025 has two: Enterprise Developer and Standard Developer. Use the one that matches production, so you don't build on a feature you can't use there.

## Disks

- Put **data** and **log** files on separate drives.
- Give **tempdb** fast storage. Local disks work if every cluster node has the same path.
- Keep **backups** on a different system, not only on another drive of the same server.
- A 64 KB allocation unit is the usual choice for data and log volumes.
- Measure: waits for data and log writes should usually stay under **10–15 ms**.

## Memory

Always set `max server memory`. Microsoft's starting point is **75% of the memory that other programs and instances don't use**. Example for a dedicated server with 64 GB:

```sql
-- 75% of 64 GB = 48 GB = 49152 MB
EXEC sp_configure 'show advanced options', 1;
RECONFIGURE;
EXEC sp_configure 'max server memory (MB)', 49152;
RECONFIGURE;
```

It applies at once. If you set it lower, SQL Server drops cached data, so do it at a quiet time. Then watch free memory in Windows and adjust.

## tempdb

- **8 logical processors or fewer:** one data file for each.
- **More than 8:** start with 8 files. Add 4 at a time only if you still see contention.
- Make all files **the same size**, with the same growth, and large enough for normal work.
- Trace flags 1117 and 1118 aren't needed from SQL Server 2016. Their behavior is the default for tempdb.

## Names

These are examples. What matters is that everyone uses the same rule:

| Item | Example |
|---|---|
| Database | `CRM_Prod` |
| Service account | `svc_sqlcrm` |
| Availability group | `AG_CRM` |

## Verify

```sql
SELECT SERVERPROPERTY('Edition') AS edition, SERVERPROPERTY('ProductVersion') AS version;

SELECT name, value_in_use FROM sys.configurations WHERE name = 'max server memory (MB)';

SELECT name, type_desc, size/128 AS size_mb, growth, physical_name FROM tempdb.sys.database_files;
```

Check that the edition is right, memory isn't 2147483647 (no limit), and the tempdb data files have equal sizes. Then **test a failover and a restore** before production.

Nothing here was run on a real SQL Server.

Sources: [editions 2025](https://learn.microsoft.com/en-us/sql/sql-server/editions-and-components-of-sql-server-2025),
[editions 2022](https://learn.microsoft.com/en-us/sql/sql-server/editions-and-components-of-sql-server-2022),
[memory settings](https://learn.microsoft.com/en-us/sql/database-engine/configure-windows/server-memory-server-configuration-options),
[tempdb](https://learn.microsoft.com/en-us/sql/relational-databases/databases/tempdb-database),
[separate drives](https://learn.microsoft.com/en-us/sql/relational-databases/policy-based-management/place-data-and-log-files-on-separate-drives),
[slow disks](https://learn.microsoft.com/en-us/troubleshoot/sql/database-engine/performance/troubleshoot-sql-io-performance)

---

## See also

- [SQL Server — How It Works](how-it-works.md)
- [SQL Server — Ports](ports.md)
- [SQL Server — Deploy](../deploy/index.md)
