---
tags:
  - architecture
  - linux
  - postgresql
description: "How PostgreSQL works: processes, memory, the write-ahead log, old row versions, vacuum and streaming replication."
---
# PostgreSQL — How It Works

<div class="kb-summary">
How PostgreSQL handles a change, cleans up old rows and keeps a standby up to date.

*Applies to: PostgreSQL 15 to 19 on Linux*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
app: "App"
be: "Backend process\n(one for each\nconnection)"
wal: "Write-ahead log\non disk"
data: "Data files\non disk"
st: "Standby"
app -> be: "1. change"
be -> wal: "2. log first,\nthen commit"
be -> data: "3. later:\ncheckpoint"
wal -> st: "streaming\nreplication"
```

## Processes

| Process | What it does |
|---|---|
| `postgres` (the main one) | Listens, and starts a new process for each connection |
| Backend | Serves **one** client connection |
| `checkpointer` | Writes all changed pages to the data files from time to time |
| `background writer` | Writes some changed pages early, so backends wait less |
| `walwriter` | Writes the log to disk |
| `autovacuum` | Cleans up old row versions and updates statistics |
| `walsender` / `walreceiver` | Send and receive the log for replication |

One process for each connection uses memory and time. That's why busy systems use a [connection pool](integrations.md#pgbouncer).

## What happens to a change

1. The backend changes the page in shared memory (`shared_buffers`).
2. It writes the change to the **write-ahead log (WAL)**. At `COMMIT`, the log goes to disk, and then the app gets its answer.
3. A checkpoint writes the changed pages to the data files later.

After a crash, PostgreSQL reads the log from the last checkpoint and repeats the changes. This runs by itself at startup. **Don't stop it.**

## Old row versions and vacuum

An `UPDATE` doesn't change a row in place. It writes a **new version** and leaves the old one for transactions that still need it. `VACUUM` removes old versions later.

- `VACUUM` lets PostgreSQL **use the space again**. It usually doesn't make the file smaller.
- `VACUUM FULL` makes the file smaller, but it **locks the table completely** and needs free space for a copy.
- One old open transaction can stop the cleanup of all newer dead rows.
- **Never turn autovacuum off.** It also protects you from *transaction ID wraparound*. If that protection fails, PostgreSQL stops accepting changes to protect your data.

```sql
-- tables with the most dead rows
SELECT relname, n_dead_tup, n_live_tup, last_autovacuum
FROM pg_stat_user_tables ORDER BY n_dead_tup DESC LIMIT 10;

-- how close each database is to a forced vacuum
SELECT datname, age(datfrozenxid) AS xid_age,
       current_setting('autovacuum_freeze_max_age') AS forced_at
FROM pg_database ORDER BY 2 DESC;
```

## Streaming replication

The primary sends its log to the standby, and the standby repeats the changes. **It's asynchronous by default**, so a failover can lose the last commits.

It becomes synchronous only when `synchronous_standby_names` has a value. Then `synchronous_commit` decides how long a commit waits:

| `synchronous_commit` | The commit waits until |
|---|---|
| `on` (default) | The standby has the log safely on disk |
| `remote_apply` | The standby has also applied it, so queries there can see it |
| `remote_write` | The standby has written it, but maybe not to disk |
| `local` | Only the primary has it on disk |
| `off` | **It doesn't wait at all.** A crash can lose the last commits |

**With only one synchronous standby, writes stop when that standby is down.** Use at least two, or accept asynchronous.

### Replication slots

A slot makes the primary keep the log until the standby has read it. If the standby is gone, **the log grows until the disk is full**. Set a limit with `max_slot_wal_keep_size`. The default is no limit.

```sql
SELECT slot_name, active, wal_status,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS kept
FROM pg_replication_slots;
```

## Verify

On the primary:

```sql
SELECT application_name, state, sync_state, replay_lag FROM pg_stat_replication;
```

It works when each standby shows `streaming`, and `sync_state` is what you planned. An empty result means no standby is connected.

Nothing here was run on a production server.

Sources: [write-ahead log](https://www.postgresql.org/docs/current/wal-intro.html),
[vacuum](https://www.postgresql.org/docs/current/routine-vacuuming.html),
[replication](https://www.postgresql.org/docs/current/warm-standby.html),
[commit settings](https://www.postgresql.org/docs/current/runtime-config-wal.html),
[slot limits](https://www.postgresql.org/docs/current/runtime-config-replication.html)

---

## See also

- [PostgreSQL — Design Standards](design-standards.md)
- [PostgreSQL — Integrations](integrations.md)
- [PostgreSQL — Common Issues](../troubleshooting/common-issues.md)
