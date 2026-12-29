---
tags:
  - linux
  - troubleshooting
search:
  boost: 1.5
description: "Fix common MySQL problems: failed logins, too many connections, blocking, slow queries, full disks, broken replication and deadlocks."
---
# MySQL / MariaDB — Common Issues

<div class="kb-summary">
Common MySQL problems, how to find the cause, and the safe first step for each one.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
q: "What is wrong?" {shape: diamond}
a: "Check the service and its log"
b: "Check the account and host"
c: "Look for blocking"
d: "Find what is using the space"
e: "Read the last error"
q -> a: "No answer"
q -> b: "Login fails"
q -> c: "Slow"
q -> d: "Disk full"
q -> e: "Replication broken"
```

!!! note "What was checked"
    The facts come from the [MySQL 9.7 manual](https://dev.mysql.com/doc/refman/9.7/en/) and Percona's guides. Nothing here was run on a production server. **MariaDB is a different product now**, and some of these commands don't work there.

## Before you begin

- **Access:** a MySQL admin account, and root on the server
- **Changes:** read first. **Save the log and the exact error** before you restart anything
- **Names:** replace anything in `<angle brackets>` with your own value

!!! danger "Don't use the old flowchart"
    An older version of this page had a flowchart with missing labels. **Don't use saved or printed copies.**

## The Server Doesn't Answer

```bash
systemctl status mysqld
sudo tail -50 /var/log/mysqld.log
df -h <data_folder>
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

On Ubuntu, the service is called `mysql`, and the log is usually `/var/log/mysql/error.log`. Common causes are a full disk, a mistake in a settings file and wrong file permissions.

After a crash, MySQL repairs itself when it starts, and this can take a while. **Don't stop it while it's doing that.**

## Logins Fail

| Message | What it usually means |
|---|---|
| `Access denied for user` | Wrong password, or no account for that user **and host** |
| `Host is not allowed to connect` | No account matches the computer you're connecting from |
| `Authentication plugin ... cannot be loaded` | The app's driver is too old for `caching_sha2_password` |
| `Can't connect to MySQL server` | MySQL is down, or the network or firewall blocks it |

In MySQL, `'app'@'10.0.1.5'` and `'app'@'%'` are **two different accounts**. See which ones exist:

```sql
SELECT user, host, plugin, account_locked, password_expired
FROM mysql.user ORDER BY user, host;
```

Don't start MySQL with `--skip-grant-tables` to get in. It turns off all passwords and access rights.

## Too Many Connections

```sql
SELECT user, substring_index(host, ':', 1) AS client, command, count(*) AS total
FROM performance_schema.processlist
GROUP BY 1, 2, 3 ORDER BY total DESC;
```

MySQL keeps one extra connection for administrators, so you can usually still get in. Ask the owner of the app at the top of the list to fix it. A higher `max_connections` uses more memory, so treat it as a short-term fix.

## Queries Are Slow

1. Look for [blocked sessions](../operations/procedures.md#end-a-stuck-session)
2. Check the server for high CPU use, swapping or slow disks:

    ```bash
    vmstat 1 5
    iostat -xz 1 5
    free -h
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

3. Find what uses the most time:

    ```sql
    SELECT query, db, exec_count, total_latency, avg_latency, rows_examined
    FROM sys.statement_analysis LIMIT 10;
    ```

4. Look at the plan with `EXPLAIN`. **`EXPLAIN ANALYZE` really runs the query**
5. If the plan's row counts are far off, run `ANALYZE TABLE <table>;` at a quiet time

## The Disk Is Filling Up

**Never delete MySQL's files by hand.** You can lose the whole database.

1. See what's using the space:

    ```bash
    sudo du -xh --max-depth=1 <data_folder>
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

2. If it's the binary logs, [clean them up safely](../operations/procedures.md#clean-up-binary-logs)
3. If `ibtmp1` is large, a query made a huge temporary table. Find the query first. The file shrinks when MySQL restarts
4. If the `undo` files are large, look for a transaction that has been open for a long time
5. Add disk space if you can. That's the safest fix

Deleting rows doesn't free disk space. `OPTIMIZE TABLE` can, but it needs **more** space while it runs.

## Replication Stopped

```sql
SHOW REPLICA STATUS\G
```

| What you see | What to do |
|---|---|
| `Replica_IO_Running: Connecting` | Check the network, the login and the certificate |
| Error 1236, and the log file is missing | The source removed files the replica needed. Rebuild the replica |
| Error 1062 or 1032 | **The data is different.** Find out who wrote to the replica, then rebuild it |

Don't skip the error. Replication starts again, but the replica stays wrong. See [Add a replica](../operations/procedures.md#add-a-replica).

## Deadlocks

MySQL undoes one of the transactions by itself. `SHOW ENGINE INNODB STATUS\G` shows the last one. The app should try again, and the lasting fix is to change rows in the same order everywhere.

## Signs of Damaged Data

Watch for `Database page corruption` in the error log, or crashes that keep coming back.

!!! danger "Stop and get help"
    Stop the apps, then stop MySQL and **copy the whole data folder** before you try anything. `innodb_force_recovery` can lose data at higher levels. Use it only to dump the data, on a copy, with expert help. A restore or a healthy replica is often the safest way back.

Find out why it happened. A failing disk will do it again.

## Verify resolution

- The app works, and its owner agrees
- The error log has no new errors
- The [health check](../operations/health-checks.md) passes

## See also

- [MySQL — Diagnostics](diagnostics.md)
- [MySQL — Escalation](escalation.md)
- [MySQL — Health checks](../operations/health-checks.md)
