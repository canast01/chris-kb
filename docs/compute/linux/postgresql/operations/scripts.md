---
tags:
  - linux
  - operations
description: "PostgreSQL automation scripts — base backup, WAL archiving, replication lag monitor, bloat report, long-running transaction alert, and connection trend..."
---
# PostgreSQL — Scripts

<div class="kb-summary">
PostgreSQL automation scripts — base backup, WAL archiving, replication lag monitor, bloat report, long-running transaction alert, and connection trend logging.

*Applies to: RHEL / Ubuntu LTS*
</div>
![PostgreSQL — Scripts](../../../../assets/compute-linux-postgresql-operations-scripts.svg)

## Before you begin

- **Access:** root or sudo-capable account on target hosts
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Nightly Base Backup

```bash
#!/bin/bash
# Stop on any error, so a failed backup never reaches the cleanup step
set -euo pipefail
BACKUP_DIR="/backup/postgresql/$(date +%F)"
mkdir -p "$BACKUP_DIR"
pg_basebackup -U replication -D "$BACKUP_DIR" -Ft -z -P -Xs
# -mindepth 1 protects /backup/postgresql itself
find /backup/postgresql/ -mindepth 1 -maxdepth 1 -type d -mtime +14 -exec rm -rf {} +
echo "Base backup complete: $BACKUP_DIR"
```

## Replication Lag Monitor

```bash
#!/bin/bash
# Run on a streaming replica (not one that only restores archived WAL).
# The monitor role needs pg_monitor to see replication status: GRANT pg_monitor TO monitor;
MAX_LAG=30

alert() {
  echo "CRITICAL: $1 on $(hostname)"
  echo "CRITICAL: $1 on $(hostname)" | mail -s "PostgreSQL Replication Alert" dba@example.com
  exit 2
}

# Lag counts only when received WAL is still waiting to be replayed,
# so an idle primary does not cause a false alarm.
STATUS=$(psql -X -w -U monitor -d postgres -At -F '|' -c "
  SELECT pg_is_in_recovery(),
         (SELECT count(*) FROM pg_stat_wal_receiver WHERE status = 'streaming'),
         CASE WHEN pg_last_wal_receive_lsn() = pg_last_wal_replay_lsn() THEN 0
              ELSE EXTRACT(EPOCH FROM now() - pg_last_xact_replay_timestamp())::int
         END;") || alert "Cannot read replication status"

IFS='|' read -r RECOVERY STREAMING LAG <<< "$STATUS"
[ "$RECOVERY" = "t" ] || alert "Server is not a replica"
[ "$STREAMING" = "1" ] || alert "Replica is not streaming, or the monitor role lacks pg_monitor"
[[ "$LAG" =~ ^[0-9]+$ ]] || alert "Replication lag is unknown"
[ "$LAG" -le "$MAX_LAG" ] || alert "Replication lag is ${LAG}s"
echo "OK: replication running"
```


```text title="Expected output"
OK: replication running
```

## Bloat Report

```sql
SELECT relname,
       n_dead_tup,
       n_live_tup,
       ROUND(100.0 * n_dead_tup / NULLIF(n_live_tup + n_dead_tup, 0), 1) AS dead_pct,
       last_autovacuum
FROM pg_stat_user_tables
WHERE n_live_tup > 1000
ORDER BY dead_pct DESC NULLS LAST
LIMIT 20;
```

## Long-Running Transaction Alert

```sql
SELECT pid, usename, state, query_start,
       now() - query_start AS duration,
       left(query, 80) AS query_snippet
FROM pg_stat_activity
WHERE state != 'idle'
  AND now() - query_start > interval '5 minutes'
ORDER BY duration DESC;
```

## Index Usage Report

```sql
-- Check usage on every replica, and how long statistics have been collected,
-- before dropping an index. Unique and primary key indexes are excluded.
SELECT s.schemaname, s.relname, s.indexrelname, s.idx_scan
FROM pg_stat_user_indexes s
JOIN pg_index i ON i.indexrelid = s.indexrelid
WHERE s.idx_scan = 0
  AND NOT i.indisunique
ORDER BY s.schemaname, s.relname;
```

## Connection Count Trend

```bash
psql -U monitor -Atc "SELECT now(), count(*) FROM pg_stat_activity;" \
  >> /var/log/pg-connections.csv
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Postgresql — Procedures](../procedures/)
- [Postgresql — CLI Reference](../cli-reference/)
- [Postgresql — Health Checks](../health-checks/)
