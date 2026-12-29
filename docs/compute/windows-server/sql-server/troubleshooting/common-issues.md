---
tags:
  - windows
  - troubleshooting
search:
  boost: 1.5
description: "Fix common SQL Server problems: no connection, failed logins, slow queries, blocking, a full log, replicas out of sync and damaged data."
---
# SQL Server — Common Issues

<div class="kb-summary">
Common SQL Server problems, how to find the cause, and the safe first step for each one.

*Applies to: SQL Server 2019, 2022 and 2025 on Windows Server*
</div>

```d2
direction: down
q: "What is wrong?" {shape: diamond}
a: "Check the service and its log"
b: "Read the state in the error log"
c: "Look for blocking"
d: "Find what holds the log"
e: "Check each replica"
q -> a: "No connection"
q -> b: "Login fails"
q -> c: "Slow"
q -> d: "Log full"
q -> e: "Out of sync"
```

!!! note "What was checked"
    The facts come from [Microsoft's SQL Server documentation](https://learn.microsoft.com/en-us/sql/sql-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** `sysadmin` in SQL Server, and local administrator on the server
- **Changes:** read first. **Save the log and the exact error** before you restart anything
- **Names:** replace anything in `<angle brackets>` with your own value

!!! danger "Don't use the old flowchart"
    An older version of this page had a flowchart with missing labels. **Don't use saved or printed copies.**

## You Can't Connect

1. On the server, check the service:

    ```powershell
    Get-Service 'MSSQL*' | Select-Object Name, Status
    ```

2. From the other computer, check the port:

    ```powershell
    Test-NetConnection <server> -Port 1433
    ```

3. If the service is stopped, read the newest `ERRORLOG` file in SQL Server's `Log` folder, and the Windows Application log

| What you see | What to check |
|---|---|
| The service won't start | The disk is full, a file or folder is missing, or the service account's password changed |
| It stopped after a certificate change | The service account [can't read the private key](../security/encryption.md#encrypt-connections) |
| The port is closed | The firewall, or TCP/IP is turned off |
| Only a named instance fails | SQL Server Browser, UDP 1434, or a port that changed |
| "Certificate chain ... not trusted" | Newer drivers encrypt by default. [Install a trusted certificate](../security/encryption.md#encrypt-connections) |

After a crash, a database may show `RECOVERING` for a while. **Don't restart again.** The error log shows how far it is.

## Logins Fail

Read the state number in the error log. See [Find out why a login failed](../security/authentication.md#find-out-why-a-login-failed).

"Cannot generate SSPI context" is about Kerberos. See [Check Kerberos](../security/authentication.md#check-kerberos).

## Queries Are Slow

1. Look for [blocking](../operations/procedures.md#end-a-blocking-session)
2. Check the server for high CPU use, low memory and slow disks
3. Ask what changed: an update, a new app version, or much more data
4. Find the queries that use the most CPU:

    ```sql
    SELECT TOP (10) qs.total_worker_time / 1000 AS total_cpu_ms, qs.execution_count,
           qs.total_worker_time / qs.execution_count / 1000 AS avg_cpu_ms,
           LEFT(t.text, 200) AS query
    FROM sys.dm_exec_query_stats AS qs
    CROSS APPLY sys.dm_exec_sql_text(qs.sql_handle) AS t
    ORDER BY qs.total_worker_time DESC;
    ```

5. If Query Store is on, open **Regressed Queries** in Management Studio. It shows queries that got slower

SQL Server may suggest missing indexes. **Don't create them all.** Each one makes writes slower, and many overlap. Test one at a time.

SQL Server using most of the memory is normal. It keeps data there on purpose.

## The Log Is Full

Error 9002 means that the database can be read, but not changed. **Never delete the log file.**

Find out what holds the log:

```sql
SELECT name, recovery_model_desc, log_reuse_wait_desc
FROM sys.databases WHERE name = N'<database>';
```

| Value | What to do |
|---|---|
| `LOG_BACKUP` | Take a log backup, then find out why the scheduled ones stopped |
| `ACTIVE_TRANSACTION` | Find the old transaction with `DBCC OPENTRAN;` in that database, and ask its owner |
| `AVAILABILITY_REPLICA` | A [replica is behind](#replicas-arent-in-sync) |
| `REPLICATION` | Check the replication or CDC jobs |

If the disk is full, make room for the log to grow, or add a second log file on another disk for now.

Don't switch to the simple recovery model to empty the log. **It breaks the log backups**, so you can't go back to a point in time until the next full or differential backup.

## Replicas Aren't in Sync

Run the [availability group check](../operations/health-checks.md#run-this-routine) on the primary.

| What you see | What to do |
|---|---|
| `DISCONNECTED` | Check that server, its network and port 5022 |
| Suspended | Read the error log for the reason. Fix it, then resume |
| The send queue is growing | The network or the replica's disks are too slow |
| The redo queue is growing | The replica can't apply changes fast enough. Look for long reports on it |

Resume a database on the replica where it's suspended:

```sql
ALTER DATABASE [<database>] SET HADR RESUME;
```

While a replica is behind, the log on the primary keeps growing.

## Deadlocks

SQL Server ends one of the transactions with error 1205. The app should try again. SQL Server keeps recent deadlocks in the `system_health` session: in Management Studio, look under **Management**, then **Extended Events**. The lasting fix is to change tables in the same order everywhere.

## Damaged Data

Watch for errors 823, 824 and 825, a database that shows `SUSPECT`, or errors from `DBCC CHECKDB`.

!!! danger "Don't repair first"
    `REPAIR_ALLOW_DATA_LOSS` **deletes data** to make the errors go away. Microsoft says to restore from a good backup instead. Don't detach a `SUSPECT` database either, because you may not be able to attach it again.

1. Stop the jobs that delete old backups
2. Save the full output of `DBCC CHECKDB`
3. Take a log backup, if you can
4. Restore the last good backup under a new name, and check it with `DBCC CHECKDB`
5. Get help from Microsoft before you do anything else to the damaged database

Find out why it happened. The cause is usually storage, and it will happen again.

## Verify resolution

- The app works, and its owner agrees
- The error log has no new errors
- The [health check](../operations/health-checks.md) passes

## See also

- [SQL Server — Diagnostics](diagnostics.md)
- [SQL Server — Escalation](escalation.md)
- [SQL Server — Health checks](../operations/health-checks.md)
