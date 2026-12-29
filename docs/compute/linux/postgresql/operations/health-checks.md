---
tags:
  - linux
  - operations
description: "A PostgreSQL health check: service, connections, long transactions, replication, WAL archiving, slots, disk space and vacuum."
---
# PostgreSQL — Health Checks

<div class="kb-summary">
A short daily check of a PostgreSQL server, what a good result looks like, and where to go if one fails.

*Applies to: PostgreSQL 15 to 19 on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "The service answers"
b: "Connections have room"
c: "Nothing is stuck"
d: "Replicas and archiving work"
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
    The facts come from the [PostgreSQL 19 documentation](https://www.postgresql.org/docs/current/) and the pgBackRest guides. Nothing here was run on a production server. Try commands on a test server first.

## Before you begin

- **Access:** a role with `pg_monitor`, or the `postgres` account
- **Changes:** every check here only reads
- **Names:** replace anything in `<angle brackets>` with your own value

## Run This Routine

**1. Is it answering?**

```bash
pg_isready -h <host> -p 5432
```

```text title="Expected output"
<host>:5432 - accepting connections
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Run the rest in `psql`.

**2. Is there room for more connections?**

```sql
SELECT count(*) AS used, current_setting('max_connections') AS allowed
FROM pg_stat_activity WHERE backend_type = 'client backend';
```

**3. Is anything stuck?** This lists transactions that have been open for more than 5 minutes:

```sql
SELECT pid, usename, state, now() - xact_start AS open_for,
       pg_blocking_pids(pid) AS blocked_by, left(query, 80) AS query
FROM pg_stat_activity
WHERE xact_start < now() - interval '5 minutes'
ORDER BY xact_start;
```

**4. Are the replicas connected?** Run this on the primary:

```sql
SELECT application_name, client_addr, state, sync_state,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn)) AS behind
FROM pg_stat_replication;
```

**A replica that's disconnected isn't in the list.** Compare the list with the replicas you should have.

**5. Is archiving working?** Also on the primary:

```sql
SELECT last_archived_time, last_failed_time, failed_count FROM pg_stat_archiver;
```

**6. Is a slot holding WAL files?** Also on the primary:

```sql
SELECT slot_name, active, wal_status,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS held
FROM pg_replication_slots;
```

**7. Is there disk space?**

```bash
df -h <data_folder>
df -i <data_folder>
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## What Good Looks Like

These limits are starting points, not PostgreSQL rules. Set your own from what's normal for you.

| Check | Good | If not |
|---|---|---|
| Connections | Under 80% of the limit | Find the app with too many |
| Open transactions | None you can't explain | [End a stuck session](procedures.md#end-a-stuck-session) |
| Replicas | All listed and `streaming` | Check the replica's log and the network |
| Archiving | The last success is newer than the last failure | Fix it today, or the disk can fill up |
| Slots | Active, and holding little | Find the owner before you drop one |
| Disk | Under 80% used | Grow it. **Don't delete files from `pg_wal`** |

A slot with no reader keeps WAL files forever by default. `max_slot_wal_keep_size` sets a limit, but a replica that falls too far behind must then be rebuilt.

## Check One Replica

Run this on the replica:

```sql
SELECT pg_is_in_recovery() AS is_replica,
       (SELECT status FROM pg_stat_wal_receiver) AS receiver,
       pg_last_wal_receive_lsn() AS received,
       pg_last_wal_replay_lsn() AS applied,
       now() - pg_last_xact_replay_timestamp() AS last_change_age;
```

`last_change_age` also grows when the primary is quiet. It's only a problem when `received` and `applied` differ, or `receiver` is empty.

**Matching row estimates don't prove that a replica is healthy.** Trust the checks above.

## Weekly: Check Growth

```sql
SELECT datname, pg_size_pretty(pg_database_size(datname)) AS size
FROM pg_database ORDER BY pg_database_size(datname) DESC;

SELECT relid::regclass AS table_name,
       pg_size_pretty(pg_total_relation_size(relid)) AS total,
       n_dead_tup, last_autovacuum
FROM pg_stat_user_tables
ORDER BY pg_total_relation_size(relid) DESC LIMIT 20;
```

Check transaction ID age too. PostgreSQL stops accepting writes if it gets close to 2 billion:

```sql
SELECT datname, age(datfrozenxid) AS xid_age
FROM pg_database ORDER BY 2 DESC;
```

Autovacuum normally steps in at 200 million. If the number keeps climbing well past that, find out why autovacuum isn't finishing.

## Verify

- Every check passed, or has an owner and a ticket
- You wrote down the date and the results

## See also

- [PostgreSQL — Procedures](procedures.md)
- [PostgreSQL — Backup and restore](backup-restore.md)
- [PostgreSQL — Common issues](../troubleshooting/common-issues.md)
