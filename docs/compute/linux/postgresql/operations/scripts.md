---
tags:
  - linux
  - operations
description: "PostgreSQL scripts: a checked nightly base backup, a replication lag alert, and reports for dead rows, long transactions and unused indexes."
---
# PostgreSQL — Scripts

<div class="kb-summary">
Small scripts and reports for backups, replication lag, dead rows, long transactions and unused indexes.

*Applies to: PostgreSQL 15 to 19 on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "Take the backup"
q: "Does pg_verifybackup pass?" {shape: diamond}
b: "Give it its final name"
c: "Remove old backups"
d: "Stop, and keep the old backups"
a -> q
q -> b: "Yes"
b -> c
q -> d: "No"
```

!!! note "What was checked"
    The facts come from the [PostgreSQL 19 documentation](https://www.postgresql.org/docs/current/) and the pgBackRest guides. Nothing here was run on a production server. Try commands on a test server first.

## Before you begin

- **Access:** a `REPLICATION` role for the backup, and a `pg_monitor` role for the reports
- **Changes:** test each script on a test server first. The backup script **deletes old backups**
- **Names:** replace anything in `<angle brackets>` with your own value

Keep passwords in a `~/.pgpass` file with mode `600`, not in the scripts.

## Nightly Base Backup

This checks each backup before it removes an old one. A failed night never costs you a good backup.

```bash
#!/bin/bash
set -euo pipefail
umask 077
HOST="<primary>"
ROOT="/backup/postgresql"
KEEP_DAYS=14
NAME="base-$(date +%F-%H%M)"

# Stop if the backup disk isn't mounted
mountpoint -q /backup || { echo "ERROR: /backup is not mounted" >&2; exit 1; }
mkdir -p "$ROOT"

pg_basebackup -w -h "$HOST" -U <replication_role> -D "$ROOT/$NAME.partial" -X stream
pg_verifybackup "$ROOT/$NAME.partial"
mv "$ROOT/$NAME.partial" "$ROOT/$NAME"

# Runs only after a good backup, and only touches folders this script made
find "$ROOT" -mindepth 1 -maxdepth 1 -type d -name 'base-*' \
  -mtime +"$KEEP_DAYS" -exec rm -rf {} +
echo "OK: $ROOT/$NAME"
```

```text title="Expected output"
backup successfully verified
OK: /backup/postgresql/base-2026-12-29-0100
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

- To go back to a point in time, you also need [WAL archiving](backup-restore.md)
- Copy the backups to another place, and test a restore
- Get an alert when the script fails **and** when it doesn't run at all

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

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## Dead Row Report

```sql
SELECT relname, n_dead_tup, n_live_tup,
       round(100.0 * n_dead_tup / nullif(n_live_tup + n_dead_tup, 0), 1) AS dead_pct,
       last_autovacuum
FROM pg_stat_user_tables
WHERE n_live_tup > 1000
ORDER BY dead_pct DESC NULLS LAST LIMIT 20;
```

These numbers are estimates.

## Long Transactions

```sql
SELECT pid, usename, state, now() - xact_start AS open_for, left(query, 80) AS query
FROM pg_stat_activity
WHERE xact_start < now() - interval '5 minutes'
ORDER BY xact_start;
```

This also finds sessions that are `idle in transaction`. They stop vacuum from cleaning up.

## Unused Indexes

```sql
SELECT s.schemaname, s.relname, s.indexrelname, s.idx_scan,
       pg_size_pretty(pg_relation_size(s.indexrelid)) AS size
FROM pg_stat_user_indexes s
JOIN pg_index i ON i.indexrelid = s.indexrelid
WHERE s.idx_scan = 0 AND NOT i.indisunique
ORDER BY pg_relation_size(s.indexrelid) DESC;
```

**Don't drop an index because of this list alone.** Each replica keeps its own counts, and a counter reset makes every index look unused. Some are only needed for month-end jobs.

## Connection Trend

```bash
psql -w -U <monitor_role> -d postgres -Atc \
  "SELECT now(), count(*) FROM pg_stat_activity WHERE backend_type = 'client backend';" \
  >> "$HOME/pg-connections.log"
```

```text title="Expected output"
(no output: one line is added to the file)
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## Verify

- The newest backup folder has today's date, and its name doesn't end in `.partial`
- A test alert reached the right people
- Each report matches what you see in `psql`

## See also

- [PostgreSQL — Procedures](procedures.md)
- [PostgreSQL — Backup and restore](backup-restore.md)
- [PostgreSQL — Health checks](health-checks.md)
