---
tags:
  - windows
  - operations
description: "A SQL Server health check: services, database state, backups, failed jobs, blocking, availability groups, disk space and CHECKDB."
---
# SQL Server — Health Checks

<div class="kb-summary">
A short daily check of SQL Server, what a good result looks like, and where to go if one fails.

*Applies to: SQL Server 2019, 2022 and 2025 on Windows Server*
</div>

```d2
direction: down
a: "Services are running"
b: "Databases are online"
c: "Backups are recent"
d: "No failed jobs or blocking"
e: "Replicas and disks are healthy"
q: "Did all of them pass?" {shape: diamond}
f: "Write down the date"
g: "Open the common issues page"
a -> b
b -> c
c -> d
d -> e
e -> q
q -> f: "Yes"
q -> g: "No"
```

!!! note "What was checked"
    The facts come from [Microsoft's SQL Server documentation](https://learn.microsoft.com/en-us/sql/sql-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** a login with `VIEW SERVER STATE`, and read access to `msdb`
- **Changes:** every check here only reads
- **Names:** replace anything in `<angle brackets>` with your own value

## Run This Routine

**1. Are the services running?**

```powershell
Get-Service -Name 'MSSQL*', 'SQLAgent*', 'SQLSERVERAGENT' -ErrorAction SilentlyContinue |
  Select-Object Name, Status, StartType
```

**2. Are the databases online?** This should return no rows, apart from databases that you keep in another state on purpose:

```sql
SELECT name, state_desc FROM sys.databases WHERE state_desc <> 'ONLINE';
SELECT sqlserver_start_time FROM sys.dm_os_sys_info;
```

A start time you can't explain means that the server restarted.

**3. Are the backups recent?**

```sql
SELECT d.name, d.recovery_model_desc,
       MAX(CASE WHEN b.type = 'D' THEN b.backup_finish_date END) AS last_full,
       MAX(CASE WHEN b.type = 'L' THEN b.backup_finish_date END) AS last_log
FROM sys.databases AS d
LEFT JOIN msdb.dbo.backupset AS b ON b.database_name = d.name
WHERE d.name <> 'tempdb'
GROUP BY d.name, d.recovery_model_desc
ORDER BY last_full;
```

`NULL` means that this server has no record of a backup. In an availability group, the backup may be recorded on another replica.

**4. Did any jobs fail?** This covers yesterday and today:

```sql
SELECT j.name, h.run_date, h.run_time, h.message
FROM msdb.dbo.sysjobhistory AS h
JOIN msdb.dbo.sysjobs AS j ON j.job_id = h.job_id
WHERE h.step_id = 0 AND h.run_status = 0
  AND h.run_date >= CONVERT(int, CONVERT(char(8), DATEADD(DAY, -1, GETDATE()), 112))
ORDER BY h.run_date DESC, h.run_time DESC;
```

**5. Is anything blocked?**

```sql
SELECT session_id, blocking_session_id, wait_type, wait_time / 1000 AS wait_seconds
FROM sys.dm_exec_requests WHERE blocking_session_id <> 0;
```

**6. Is the availability group healthy?** Run this on the primary. A secondary only knows about itself:

```sql
SELECT ar.replica_server_name, DB_NAME(drs.database_id) AS db,
       drs.synchronization_state_desc, drs.synchronization_health_desc,
       drs.is_suspended, drs.log_send_queue_size, drs.redo_queue_size
FROM sys.dm_hadr_database_replica_states AS drs
JOIN sys.availability_replicas AS ar ON ar.replica_id = drs.replica_id;
```

**7. Is there disk space?**

```sql
SELECT DISTINCT vs.volume_mount_point,
       vs.total_bytes / 1073741824 AS total_gb,
       vs.available_bytes / 1073741824 AS free_gb
FROM sys.master_files AS f
CROSS APPLY sys.dm_os_volume_stats(f.database_id, f.file_id) AS vs;
```

## What Good Looks Like

These limits are starting points, not Microsoft rules. Set your own from what's normal for you.

| Check | Good | If not |
|---|---|---|
| Databases | All `ONLINE` | [Common issues](../troubleshooting/common-issues.md) |
| Backups | As recent as you promised the owner | [Backup and restore](backup-restore.md) |
| Blocking | Nothing for more than a minute | [End a blocking session](procedures.md#end-a-blocking-session) |
| Replicas | `HEALTHY`, not suspended, queues not growing | [Replicas aren't in sync](../troubleshooting/common-issues.md#replicas-arent-in-sync) |
| Disk | At least 20% free | Grow it. **Don't delete database files** |

A replica that isn't synchronous shows `SYNCHRONIZING`. That's normal for it.

## Weekly: Check the Logs

```sql
SELECT name, log_reuse_wait_desc FROM sys.databases
WHERE log_reuse_wait_desc NOT IN ('NOTHING', 'CHECKPOINT');
DBCC SQLPERF(LOGSPACE);
```

If a database always shows `LOG_BACKUP`, check that its log backups run.

## Weekly: Check for Damage

See when `DBCC CHECKDB` last finished with no errors:

```sql
SELECT name, DATABASEPROPERTYEX(name, 'LastGoodCheckDbTime') AS last_good_check
FROM sys.databases WHERE name <> 'tempdb';
```

A date in 1900 means never. See [Check a database for damage](procedures.md#check-a-database-for-damage).

## Verify

- Every check passed, or has an owner and a ticket
- You wrote down the date and the results

## See also

- [SQL Server — Procedures](procedures.md)
- [SQL Server — Scripts](scripts.md)
- [SQL Server — Common issues](../troubleshooting/common-issues.md)
