---
tags:
  - linux
  - troubleshooting
description: "MySQL or MariaDB is slow, stuck or down? Read the error log, find who blocks whom, check the disk, the slow queries and the replicas."
---
# MySQL / MariaDB — Diagnostics

<div class="kb-summary">
MySQL is slow, stuck or down? Five checks, in this order.

*Applies to: MySQL 8.x and MariaDB 10.x and later*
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

- **Access:** an account with `PROCESS` and `REPLICATION CLIENT`. To end sessions of others: `CONNECTION_ADMIN`
- **Write down:** the exact error, the time, the database, and who is affected
- **Ask:** what was changed just before? A new version, a job, a backup?
- **Safe steps:** everything only reads, unless it says something else

!!! danger "Before you end a session"
    Its work that isn't finished yet is **undone**. After a long change, that can take as long as the change itself, and everyone goes on waiting. Ask the owner of the application first. **Never restart the server to make it faster:** it undoes the same work before it opens again.

## 1. Error Log

```bash
# The name of the service: mysqld (Red Hat), mysql (Ubuntu) or mariadb
systemctl status mysqld
sudo journalctl -u mysqld --since "1 hour ago"
sudo tail -100 /var/log/mysqld.log          # Red Hat
sudo tail -100 /var/log/mysql/error.log     # Ubuntu
```

**It says that data is damaged?** Stop here. Copy the data folder before anyone repairs something, and call your database team.

## 2. Who Blocks Whom?

```sql
-- MySQL
SELECT wait_age_secs, locked_table_name, waiting_pid, waiting_query,
       blocking_pid, blocking_query, blocking_trx_age
FROM sys.innodb_lock_waits\G
```

`blocking_query` is `NULL`? Then the blocker is **asleep**, with work that was never finished. That's very common.

```sql
-- Who is it? And which work has been open longest?
SELECT t.trx_mysql_thread_id AS pid, p.user, p.host, p.command,
       TIMESTAMPDIFF(SECOND, t.trx_started, NOW()) AS open_sec, t.trx_rows_modified
FROM information_schema.innodb_trx t
JOIN information_schema.processlist p ON p.id = t.trx_mysql_thread_id
ORDER BY open_sec DESC;
```

- **Waiting for table metadata lock:** someone wants to change a table, while an old session still uses it. Look at `sys.schema_table_lock_waits`
- **Changes something:** `KILL <pid>` ends the session and frees the locks
- `KILL QUERY <pid>` only stops the query. **The locks stay.** The old page had this wrong

??? info "MariaDB: the same question"

    ```sql
    SELECT r.trx_mysql_thread_id AS waiting_pid, b.trx_mysql_thread_id AS blocking_pid,
           LEFT(r.trx_query, 80) AS waiting_query
    FROM information_schema.innodb_lock_waits w
    JOIN information_schema.innodb_trx b ON b.trx_id = w.blocking_trx_id
    JOIN information_schema.innodb_trx r ON r.trx_id = w.requesting_trx_id;
    ```

## 3. Space

```bash
df -h /var/lib/mysql
df -i /var/lib/mysql
```

```sql
-- Often the reason: old binary logs
SHOW BINARY LOGS;
SHOW VARIABLES LIKE 'binlog_expire_logs_seconds';
```

!!! danger "Never delete these files with rm"
    Not the binary logs, and not `ib_logfile` or `#innodb_redo` either. For binary logs there is `PURGE BINARY LOGS`, and only after **all replicas and the backup** have read them.

## 4. Slow Queries

```sql
-- MySQL: the ones that take the most time. Needs no switching on
SELECT LEFT(query, 100) AS query, exec_count, total_latency, avg_latency, rows_examined_avg
FROM sys.statement_analysis LIMIT 10;
-- How will it run? This only plans it
EXPLAIN SELECT ...;
```

- **`type: ALL`** on a large table: an index is missing
- **Changes something:** the slow query log. `SET GLOBAL slow_query_log = ON;` and `SET GLOBAL long_query_time = 1;`. Switch it off afterwards, because it fills the disk
- `EXPLAIN ANALYZE` **really runs** the query

## 5. Replicas

```sql
-- On the replica. Older versions and MariaDB: SHOW SLAVE STATUS
SHOW REPLICA STATUS\G
```

| Field | Good | Otherwise |
|---|---|---|
| `Replica_IO_Running` | Yes | it can't reach the source. See `Last_IO_Error` |
| `Replica_SQL_Running` | Yes | a change doesn't fit. See `Last_SQL_Error` |
| `Seconds_Behind_Source` | small | `NULL` means that it stands still |

!!! danger "Don't skip errors"
    The old page showed `SQL_REPLICA_SKIP_COUNTER`. After that, **the two servers are no longer the same**, and nobody notices. With GTID it doesn't work at all. Find out why the data differ. If in doubt, build the replica again from a backup.

## Verify resolution

- Nobody waits for a lock any more
- There's enough free space, and the reason for the growth is known
- The replica catches up
- The user confirms it

Sources: [Lock waits](https://dev.mysql.com/doc/refman/8.4/en/sys-innodb-lock-waits.html), [Skipping transactions](https://dev.mysql.com/doc/refman/8.4/en/replication-administration-skip.html).

## See also

- [MySQL — Common Issues](common-issues.md)
- [MySQL — Escalation](escalation.md): what to collect
- [MySQL — Health Checks](../operations/health-checks.md)
