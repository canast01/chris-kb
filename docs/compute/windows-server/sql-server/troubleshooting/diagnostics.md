---
tags:
  - troubleshooting
  - windows
description: "SQL Server is slow, stuck or full? Read the error log, find who blocks whom, find out why the log is full, and check the Always On copies."
---
# SQL Server — Diagnostics

<div class="kb-summary">
SQL Server is slow, stuck or full? Five checks, in this order.

*Applies to: SQL Server 2019, 2022 and 2025*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
l: "1. Error log"
b: "2. Who blocks\nwhom?"
s: "3. Space: disk\nand log"
q: "4. Slow queries"
r: "5. The copies\n(replicas)"
l -> b -> s -> q -> r
```
## Before you begin

- **Access:** `VIEW SERVER STATE` is enough to look. To end a session, you need `ALTER ANY CONNECTION`
- **Write down:** the exact error, the time, the database, and who is affected
- **Ask:** what was changed just before? A new version, a job, a backup?
- **Safe steps:** everything only reads, unless it says something else

!!! danger "Before you end a session"
    Its work that isn't finished yet is **undone**. After a long change, that can take as long as the change itself, and everyone goes on waiting. Ask the owner of the application first. **Never restart the server to make it faster:** it undoes the same work before it opens again.

## 1. Error Log

```sql
-- The log of now, then only lines with this text
EXEC sp_readerrorlog;
EXEC sp_readerrorlog 0, 1, 'error';
-- The log from before the last restart
EXEC sp_readerrorlog 1;
```

**SQL Server doesn't start?** Then read the file, and the Windows log:

```powershell
Get-WinEvent -FilterHashtable @{ LogName = 'Application'; StartTime = (Get-Date).AddHours(-2) } |
  Where-Object ProviderName -like 'MSSQL*' | Format-Table TimeCreated, LevelDisplayName, Message -Wrap
```

## 2. Who Blocks Whom?

```sql
-- Who waits, for whom, and for how long
SELECT r.session_id, r.blocking_session_id, r.wait_type, r.wait_time / 1000 AS wait_sec,
       DB_NAME(r.database_id) AS db, LEFT(t.text, 120) AS query_text
FROM sys.dm_exec_requests r
OUTER APPLY sys.dm_exec_sql_text(r.sql_handle) t
WHERE r.blocking_session_id <> 0
ORDER BY r.wait_time DESC;
```

The **first in the chain** blocks others, but waits for nobody. It's often asleep, with work that was never finished:

```sql
SELECT s.session_id, s.status, s.login_name, s.host_name, s.program_name,
       s.open_transaction_count, s.last_request_end_time
FROM sys.dm_exec_sessions s
WHERE s.session_id IN (SELECT blocking_session_id FROM sys.dm_exec_requests WHERE blocking_session_id <> 0)
  AND s.session_id NOT IN (SELECT session_id FROM sys.dm_exec_requests WHERE blocking_session_id <> 0);
```

Tell the owner of `program_name`. **Changes something:** `KILL <session_id>` ends it. How far is the undoing? `KILL <session_id> WITH STATUSONLY`.

## 3. Space: Disk and Log

```sql
DBCC SQLPERF(LOGSPACE);
-- Why can't the log be used again?
SELECT name, recovery_model_desc, log_reuse_wait_desc FROM sys.databases;
```

| Reason | What to do |
|---|---|
| `LOG_BACKUP` | start your **normal log backup job**. Why didn't it run? |
| `ACTIVE_TRANSACTION` | find the open work: `DBCC OPENTRAN` in that database |
| `AVAILABILITY_REPLICA` | a copy is behind or gone. See step 5 |
| `REPLICATION` | the log reader or CDC stands still |
| `ACTIVE_BACKUP_OR_RESTORE` | wait for the backup |

**The disk is full, and it's urgent?** Make the disk larger, or add a second log file on another disk. Nothing is lost.

!!! danger "Never back up the log to NUL"
    An older version of this page showed `TO DISK = 'NUL'` for emergencies. SQL Server says that it worked, but **the backup is thrown away**. From then on, you can't restore to a point in time any more.

    **Did someone use it?** Make a **full or differential backup now**. Then the following log backups are useful again.

## 4. Slow Queries

```sql
-- In the database: the ones that take the most time. Needs Query Store
SELECT TOP 10 q.query_id, LEFT(qt.query_sql_text, 100) AS query_text,
       SUM(rs.count_executions) AS runs,
       SUM(rs.avg_duration * rs.count_executions) / 1000000 AS total_sec
FROM sys.query_store_query q
JOIN sys.query_store_query_text qt ON qt.query_text_id = q.query_text_id
JOIN sys.query_store_plan p ON p.query_id = q.query_id
JOIN sys.query_store_runtime_stats rs ON rs.plan_id = p.plan_id
GROUP BY q.query_id, LEFT(qt.query_sql_text, 100)
ORDER BY total_sec DESC;
```

**Was it fast yesterday?** In SSMS: database → **Query Store → Regressed Queries**. There you can go back to the old plan. That changes something, so agree on it with the owner.

## 5. Always On

Ask on the **primary**. A secondary knows only itself.

```sql
SELECT ar.replica_server_name, DB_NAME(drs.database_id) AS db,
       drs.synchronization_state_desc, drs.synchronization_health_desc, drs.is_suspended,
       drs.log_send_queue_size AS send_kb, drs.redo_queue_size AS redo_kb
FROM sys.dm_hadr_database_replica_states drs
JOIN sys.availability_replicas ar ON ar.replica_id = drs.replica_id;
```

- **`send_kb` grows:** the network, or a busy primary
- **`redo_kb` grows:** the secondary is too slow
- **`SYNCHRONIZING`** is normal for an **asynchronous** copy. Only synchronous ones show `SYNCHRONIZED`

??? info "tempdb is full or slow"

    ```sql
    SELECT SUM(unallocated_extent_page_count) * 8 / 1024 AS free_mb,
           SUM(version_store_reserved_page_count) * 8 / 1024 AS version_store_mb,
           SUM(user_object_reserved_page_count) * 8 / 1024 AS user_objects_mb
    FROM tempdb.sys.dm_db_file_space_usage;
    ```

    - **Version store is large:** an old transaction is still open
    - Many waits with `PAGELATCH` on `2:1:...`: use as many data files as processors, up to 8, all of the same size
??? info "What Microsoft needs"

    - The output of `SELECT @@VERSION;`
    - The error log, and the Windows log of that time
    - The output of steps 2, 3 and 5, **while** it happens
    - Microsoft's *SQL LogScout* collects the rest. Look through the files before you send them: they can contain data

## Verify resolution

- Nobody waits for a blocked session any more
- The reason for the full log is gone, **and a real log backup worked**
- The copies are healthy, and the queues get smaller
- The user confirms it

Sources: [Full log](https://learn.microsoft.com/en-us/sql/relational-databases/logs/troubleshoot-a-full-transaction-log-sql-server-error-9002), [Backup](https://learn.microsoft.com/en-us/sql/t-sql/statements/backup-transact-sql).

## See also

- [SQL Server — Common Issues](common-issues.md)
- [SQL Server — Escalation](escalation.md)
- [SQL Server — Health Checks](../operations/health-checks.md)
