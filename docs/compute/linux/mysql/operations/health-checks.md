---
tags:
  - linux
  - operations
description: "A MySQL health check: service, connections, blocked sessions, replication, binary logs, disk space and table growth."
---
# MySQL / MariaDB — Health Checks

<div class="kb-summary">
A short daily check of a MySQL server, what a good result looks like, and where to go if one fails.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "The server answers"
b: "Connections have room"
c: "Nothing is stuck"
d: "Replication works"
e: "The disk has space"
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
    The facts come from the [MySQL 9.7 manual](https://dev.mysql.com/doc/refman/9.7/en/) and Percona's guides. Nothing here was run on a production server. **MariaDB is a different product now**, and some of these commands don't work there.

## Before you begin

- **Access:** a monitoring account with `PROCESS`, `REPLICATION CLIENT` and read access to `performance_schema` and `sys`
- **Changes:** every check here only reads
- **Names:** replace anything in `<angle brackets>` with your own value

## Run This Routine

**1. Is it answering?** Use a [saved login](cli-reference.md#log-in):

```bash
mysqladmin --login-path=<name> ping
```

```text title="Expected output"
mysqld is alive
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

It also says this when the login is refused, so run the rest in `mysql`.

**2. Is there room for more connections?**

```sql
SHOW GLOBAL STATUS WHERE Variable_name IN ('Threads_connected', 'Max_used_connections', 'Uptime');
SHOW VARIABLES LIKE 'max_connections';
```

A low `Uptime` that you can't explain means the server restarted.

**3. Is anything stuck?** This lists transactions that have been open for more than 5 minutes:

```sql
SELECT trx_mysql_thread_id AS id, trx_state, trx_started,
       trx_rows_modified, left(trx_query, 80) AS query
FROM information_schema.innodb_trx
WHERE trx_started < now() - INTERVAL 5 MINUTE
ORDER BY trx_started;
```

**4. Is replication working?** Run this on each replica:

```sql
SHOW REPLICA STATUS\G
```

**An empty answer isn't a pass.** It means that this server isn't set up as a replica.

**5. How big are the binary logs?** Run this on the source:

```sql
SHOW BINARY LOGS;
```

**6. Is there disk space?**

```bash
df -h <data_folder>
df -i <data_folder>
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## What Good Looks Like

These limits are starting points, not MySQL rules. Set your own from what's normal for you.

| Check | Good | If not |
|---|---|---|
| Connections | Under 80% of the limit | Find the app with too many |
| Open transactions | None you can't explain | [End a stuck session](procedures.md#end-a-stuck-session) |
| `Replica_IO_Running` and `Replica_SQL_Running` | Both `Yes` | Read `Last_IO_Error` and `Last_SQL_Error` |
| `Seconds_Behind_Source` | Low, and not growing. `NULL` is a problem | Look for slow disks or one very large change |
| Binary logs | Old ones go away by themselves | [Clean them up safely](procedures.md#clean-up-binary-logs) |
| Disk | Under 80% used | Grow it. **Don't delete MySQL's files** |

`Seconds_Behind_Source` can say 0 when the network to the source is slow or broken. Always look at both threads too.

## Weekly: Check Growth

```sql
SELECT table_schema, table_name,
       round((data_length + index_length) / 1024 / 1024) AS size_mb, table_rows
FROM information_schema.tables
WHERE table_type = 'BASE TABLE'
ORDER BY data_length + index_length DESC LIMIT 20;
```

Sizes and row counts are estimates.

## Monthly: Check That Replicas Match

Replication can run without errors while the data is slightly different. Percona's `pt-table-checksum` compares them. It adds load and writes to a small table of its own, so test it first.

If it finds a difference, **find the cause and rebuild the replica**. Don't skip replication errors to make them go away.

## Verify

- Every check passed, or has an owner and a ticket
- You wrote down the date and the results

## See also

- [MySQL — Procedures](procedures.md)
- [MySQL — Backup and restore](backup-restore.md)
- [MySQL — Common issues](../troubleshooting/common-issues.md)
