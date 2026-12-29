---
tags:
  - linux
  - troubleshooting
search:
  boost: 1.5
description: "Fix common PostgreSQL problems: failed logins, too many connections, blocking, slow queries, full disks, lagging replicas and deadlocks."
---
# PostgreSQL — Common Issues

<div class="kb-summary">
Common PostgreSQL problems, how to find the cause, and the safe first step for each one.

*Applies to: PostgreSQL 15 to 19 on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
q: "What is wrong?" {shape: diamond}
a: "Check the service and its log"
b: "Check pg_hba.conf"
c: "Look for blocking"
d: "Find what is holding WAL"
e: "Check the replica's log"
q -> a: "No answer"
q -> b: "Login fails"
q -> c: "Slow"
q -> d: "Disk full"
q -> e: "Replica behind"
```

!!! note "What was checked"
    The facts come from the [PostgreSQL 19 documentation](https://www.postgresql.org/docs/current/) and the pgBackRest guides. Nothing here was run on a production server. Try commands on a test server first.

## Before you begin

- **Access:** the `postgres` account, or a role with `pg_monitor`
- **Changes:** read first. **Save the log and the exact error** before you restart anything
- **Names:** replace anything in `<angle brackets>` with your own value

!!! danger "Don't use the old flowchart"
    An older version of this page had a flowchart with missing labels. **Don't use saved or printed copies.**

## The Server Doesn't Answer

```bash
systemctl list-units 'postgresql*'
sudo journalctl -u <service> -n 50 --no-pager
df -h <data_folder>
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

The service is often `postgresql-<version>` on RHEL and `postgresql@<version>-main` on Ubuntu. PostgreSQL's own log usually gives the real reason. Common ones are a full disk, a mistake in a settings file and a port that's already in use.

**Never delete `postmaster.pid`** unless you're sure that no PostgreSQL process uses that data folder.

## Logins Fail

| Message | What it usually means |
|---|---|
| `no pg_hba.conf entry for host` | No rule matches this address, user and database |
| `password authentication failed` | Wrong password, an expired one, or no password set |
| `Peer authentication failed` | The Linux user name doesn't match the role name |
| `Connection refused` | PostgreSQL is down, or isn't listening on that address |

The first rule that matches is the only one used. Check how PostgreSQL reads the file:

```sql
SELECT line_number, type, database, user_name, address, auth_method, error
FROM pg_hba_file_rules;
```

Never change a rule to `trust` to get in. It lets people log in **without a password**.

## Too Many Connections

```sql
SELECT usename, application_name, client_addr, state, count(*)
FROM pg_stat_activity
WHERE backend_type = 'client backend'
GROUP BY 1, 2, 3, 4 ORDER BY 5 DESC;
```

Ask the owner of the app at the top of the list to fix it. A connection pooler helps when many apps connect. Raising `max_connections` needs a restart and more memory.

## Queries Are Slow

1. Look for [blocking and long transactions](../operations/procedures.md#end-a-stuck-session)
2. Check the server for high CPU use, swapping or slow disks:

    ```bash
    vmstat 1 5
    iostat -xz 1 5
    free -h
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

3. If `pg_stat_statements` is installed, find what uses the most time:

    ```sql
    SELECT calls, round(total_exec_time) AS total_ms,
           round(mean_exec_time) AS mean_ms, left(query, 80) AS query
    FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 10;
    ```

4. Look at the plan with `EXPLAIN`. **`EXPLAIN ANALYZE` really runs the query**
5. If the plan's row counts are far off, run `ANALYZE` on that table

## The Disk Is Filling Up

**Never delete files from `pg_wal`.** You can lose the whole database.

1. See what's using the space:

    ```bash
    sudo du -xh --max-depth=1 <data_folder>
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

2. If `pg_wal` is large, check [archiving and slots](../operations/health-checks.md#run-this-routine). One of them is usually broken
3. If the server log is large, move old logs to another disk
4. Add disk space if you can. That's the safest fix

A normal `DELETE` or `VACUUM` rarely frees disk space. `VACUUM FULL` needs **more** space while it runs.

## A Replica Is Behind

- Not in `pg_stat_replication`: check the replica's log, the network and the login
- `requested WAL segment has already been removed`: restore the missing files from the archive, or [rebuild the replica](../operations/procedures.md#add-a-replica)
- Connected but behind: look for a slow disk, or a long query on the replica that's holding up changes

## Deadlocks

PostgreSQL ends one of the transactions by itself. The log shows both queries. The app should try again, and the lasting fix is to lock tables and rows in the same order everywhere.

## Signs of Damaged Data

Watch for `invalid page in block` or `could not read block`.

!!! danger "Stop and get help"
    Stop the apps, then stop PostgreSQL and **copy the whole data folder** before you try anything. Don't run `pg_resetwal`, and don't turn on `zero_damaged_pages`. Both can lose data. A restore is often the safest way back.

If only an index is damaged, a rebuild can fix it. Find out why it happened first, because a failing disk will do it again.

## Verify resolution

- The app works, and its owner agrees
- The log has no new errors
- The [health check](../operations/health-checks.md) passes

## See also

- [PostgreSQL — Diagnostics](diagnostics.md)
- [PostgreSQL — Escalation](escalation.md)
- [PostgreSQL — Health checks](../operations/health-checks.md)
