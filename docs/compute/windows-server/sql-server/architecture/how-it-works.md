---
tags:
  - architecture
  - windows
  - sql-server
description: "How SQL Server stores data: the buffer pool, transaction log, recovery, availability groups and query plans."
---
# SQL Server — How It Works

<div class="kb-summary">
How SQL Server handles a change, recovers after a crash, copies data to other servers and runs a query.

*Applies to: SQL Server 2019 / 2022 / 2025*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
app: "App"
m: "Page in memory\n(buffer pool)"
l: "Transaction log\non disk"
d: "Data file\non disk"
app -> m: "1. change"
m -> l: "2. log first,\nthen commit"
m -> d: "3. later:\ncheckpoint"
```

## The parts

| Part | What it does |
|---|---|
| Buffer pool | Keeps 8 KB data pages in memory, so SQL Server reads the disk less |
| Transaction log | Records every change **before** the data file gets it |
| Lock manager | Stops two sessions from changing the same data at once |
| Query processor | Turns a query into a plan and runs it |
| SQLOS | Schedules the work and manages memory |

## What happens to a change

1. SQL Server reads the page into the buffer pool, if it isn't there yet.
2. It changes the page **in memory** and writes a log record.
3. At `COMMIT`, it writes the log to disk. Only then does the app get its answer. (With *delayed durability*, the answer can come earlier.)
4. The changed page goes to the data file later. A **checkpoint** writes changed pages, and the **lazy writer** frees memory by removing pages that aren't used much.

So a slow **log** disk makes every commit slow.

## After a crash

SQL Server reads the log. It repeats committed changes that didn't reach the data file, and undoes changes that weren't committed. This runs by itself at startup. **Don't stop it or delete the log file.** A long transaction can make it take long. Accelerated database recovery makes this faster.

## When log space is used again

| Recovery model | Space is freed after |
|---|---|
| Simple | A checkpoint |
| Full or bulk-logged | A **log backup**, if there was a checkpoint since the last backup |

In the full model, **a checkpoint alone frees nothing**. Without log backups the log grows until the disk is full. See what holds it:

```sql
SELECT name, recovery_model_desc, log_reuse_wait_desc FROM sys.databases;
```

## Always On availability groups

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
app: "App"
li: "Listener"
p: "Primary"
s: "Secondary,\nsynchronous"
a: "Secondary,\nasynchronous"
app -> li
li -> p: "goes to the\ncurrent primary"
p -> s: "waits for\nthe answer"
p -> a: "doesn't wait"
```

The primary sends **log records all the time**. That's different from *log shipping*, which copies log backup files.

| Mode | When the commit finishes | Use it for |
|---|---|---|
| Synchronous | After the secondary has also written the log | High availability on a fast network |
| Asynchronous | Without waiting | Distant sites. **A failover can lose data** |

**Synchronous doesn't always mean no data loss.** If the secondary doesn't answer within the session timeout (10 seconds by default), the primary marks it as not synchronizing and goes on without it.

**Automatic failover** happens only when all of these are true:

- Both replicas are synchronous and set to automatic failover.
- The secondary is `SYNCHRONIZED`.
- The Windows cluster has quorum.
- The group hasn't used up its allowed failovers for the period.

After a failover, open connections are cut and the app must connect again.

## How a query runs

1. **Parse:** is the text valid?
2. **Bind:** do the tables and columns exist?
3. **Optimize:** choose a plan, using statistics about the data.
4. **Execute:** run the plan and keep it in the plan cache.

Old statistics can give a bad plan. **Don't run `DBCC FREEPROCCACHE` without a plan handle on a production server.** It clears every plan, and all queries must be compiled again. To remove one bad plan, give its handle, or use Query Store.

## Verify

Check these on your own server:

```sql
-- changed pages in memory that aren't in the data files yet
SELECT DB_NAME(database_id) AS db, COUNT(*)/128 AS changed_mb
FROM sys.dm_os_buffer_descriptors WHERE is_modified = 1 GROUP BY database_id;

-- log use of the current database
SELECT total_log_size_in_bytes/1048576 AS log_mb, used_log_space_in_percent FROM sys.dm_db_log_space_usage;
```

The first query can be slow on a server with a lot of memory. Nothing here was run on a real SQL Server.

Sources: [writing pages](https://learn.microsoft.com/en-us/sql/relational-databases/writing-pages),
[the transaction log](https://learn.microsoft.com/en-us/sql/relational-databases/logs/the-transaction-log-sql-server),
[availability modes](https://learn.microsoft.com/en-us/sql/database-engine/availability-groups/windows/availability-modes-always-on-availability-groups),
[failover](https://learn.microsoft.com/en-us/sql/database-engine/availability-groups/windows/failover-and-failover-modes-always-on-availability-groups),
[query processing](https://learn.microsoft.com/en-us/sql/relational-databases/query-processing-architecture-guide),
[DBCC FREEPROCCACHE](https://learn.microsoft.com/en-us/sql/t-sql/database-console-commands/dbcc-freeproccache-transact-sql)

---

## See also

- [SQL Server — Design Standards](design-standards.md)
- [SQL Server — Ports](ports.md)
- [SQL Server — Common Issues](../troubleshooting/common-issues.md)
