---
tags:
  - linux
  - troubleshooting
description: "PostgreSQL is slow, stuck or down? Read the log, find who blocks whom, check disk space and WAL, slow queries, vacuum and standby servers."
---
# PostgreSQL — Diagnostics

<div class="kb-summary">
PostgreSQL is slow, stuck or down? Five checks, in this order.

*Applies to: PostgreSQL 15 to 18*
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

- **Access:** a role with `pg_monitor` is enough to look
- **Write down:** the exact error, the time, the database, and who is affected
- **Ask:** what was changed just before? A new version, a job, a backup?
- **Safe steps:** everything only reads, unless it says something else

!!! danger "Before you end a session"
    Its work that isn't finished yet is **undone**. After a long change, that can take as long as the change itself, and everyone goes on waiting. Ask the owner of the application first. **Never restart the server to make it faster:** it undoes the same work before it opens again.

## 1. Log

```bash
# Where is it?
sudo -u postgres psql -c "SELECT pg_current_logfile();" -c "SHOW data_directory;"
# Ubuntu
sudo tail -100 /var/log/postgresql/postgresql-*-main.log
# Red Hat
sudo sh -c 'tail -100 /var/lib/pgsql/*/data/log/*.log'
```

- **`too many clients`:** the application doesn't close its connections. Raising the limit seldom helps. A pooler such as PgBouncer does
- **`PANIC` with `No space left`:** go to [Space](#3-space)

## 2. Who Blocks Whom?

```sql
SELECT w.pid AS waiting_pid, now() - w.query_start AS waiting_for, LEFT(w.query, 60) AS waiting_query,
       b.pid AS blocking_pid, b.usename, b.application_name, b.state, now() - b.xact_start AS open_for
FROM pg_stat_activity w
JOIN pg_stat_activity b ON b.pid = ANY (pg_blocking_pids(w.pid))
ORDER BY waiting_for DESC;
```

`idle in transaction` means: the blocker is **asleep**, with work that was never finished. Tell the owner of the application.

**Both of these change something:**

| Command | What it does |
|---|---|
| `SELECT pg_cancel_backend(<pid>);` | stops the running query. **Doesn't help** with *idle in transaction* |
| `SELECT pg_terminate_backend(<pid>);` | ends the session, and frees its locks |

!!! danger "Never use kill -9"
    The whole database then restarts and repairs itself, and everyone loses the connection.

## 3. Space

```bash
df -h
sudo sh -c 'du -sh /var/lib/postgresql/*/main/pg_wal /var/lib/pgsql/*/data/pg_wal 2>/dev/null'
```

Is `pg_wal` large? Usually it's one of these two:

```sql
-- A standby that is gone, but its slot still keeps everything
SELECT slot_name, active, pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS kept
FROM pg_replication_slots;
-- The archive doesn't work
SELECT archived_count, last_archived_time, failed_count, last_failed_time FROM pg_stat_archiver;
```

!!! danger "Never delete files in pg_wal"
    The database may not start any more. Repair the reason, and PostgreSQL cleans up by itself. If it's urgent, make the disk larger.

## 4. Slow Queries

```sql
-- Needs the extension pg_stat_statements
SELECT LEFT(query, 100) AS query, calls, round((total_exec_time / 1000)::numeric, 1) AS total_sec,
       round(mean_exec_time::numeric, 1) AS mean_ms
FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 10;
-- How will it run? This only plans it
EXPLAIN SELECT ...;
```

`EXPLAIN ANALYZE` **really runs** the query. With `UPDATE` or `DELETE`, the data are changed.

**Tables that weren't cleaned up:**

```sql
SELECT relname, n_live_tup, n_dead_tup, last_autovacuum
FROM pg_stat_user_tables ORDER BY n_dead_tup DESC LIMIT 10;
-- Running now
SELECT pid, relid::regclass AS table_name, phase FROM pg_stat_progress_vacuum;
```

- `VACUUM ANALYZE <table>;` changes something, but users can go on working
- **Not `VACUUM FULL`** during the day: nobody can use the table meanwhile
- Many dead rows that never go away? An old open transaction holds them. See step 2

## 5. Standby Servers

```sql
-- On the primary
SELECT application_name, client_addr, state, sync_state,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn)) AS behind
FROM pg_stat_replication;
-- On the standby
SELECT pg_is_in_recovery(), now() - pg_last_xact_replay_timestamp() AS last_change;
```

- **A standby is missing in the list:** it isn't connected. Read **its** log
- `last_change` also grows when nobody writes anything. So look at `behind` first

## Verify resolution

- Nobody waits for a lock any more
- There's enough free space, and no slot keeps old files
- The standby servers catch up
- The user confirms it

Sources: [Monitoring](https://www.postgresql.org/docs/current/monitoring-stats.html), [Ending sessions](https://www.postgresql.org/docs/current/functions-admin.html).

## See also

- [PostgreSQL — Common Issues](common-issues.md)
- [PostgreSQL — Escalation](escalation.md): what to collect
- [PostgreSQL — Health Checks](../operations/health-checks.md)
