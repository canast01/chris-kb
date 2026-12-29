---
tags:
  - linux
  - operations
description: "MySQL scripts: a checked nightly dump, a replication alert, and reports for table sizes, slow queries, unused indexes and connections."
---
# MySQL — Scripts

<div class="kb-summary">
Small scripts and reports for backups, replication, table sizes, slow queries and unused indexes.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "Take the dump"
q: "Is it complete?" {shape: diamond}
b: "Give it its final name"
c: "Remove old dumps"
d: "Stop, and keep the old dumps"
a -> q
q -> b: "Yes"
b -> c
q -> d: "No"
```

!!! note "What was checked"
    The facts come from the [MySQL 9.7 manual](https://dev.mysql.com/doc/refman/9.7/en/) and Percona's guides. Nothing here was run on a production server. **MariaDB is a different product now**, and some of these commands don't work there.

## Before you begin

- **Access:** one account for backups and one for monitoring, each with only the rights it needs
- **Changes:** test each script on a test server first. The backup script **deletes old backups**
- **Names:** replace anything in `<angle brackets>` with your own value

Keep passwords in an options file with mode `600`, owned by the account that runs the script. Never put them in the script or on the command line:

```ini
[client]
user=<user>
password="<password>"
```

## Nightly Dump

This checks each dump before it removes an old one. A failed night never costs you a good backup.

```bash
#!/bin/bash
set -euo pipefail
umask 077
CNF=/etc/mysql/backup.cnf
ROOT="/backup/mysql"
KEEP_DAYS=14
FILE="$ROOT/full-$(date +%F-%H%M).sql.gz"

# Stop if the backup disk isn't mounted
mountpoint -q /backup || { echo "ERROR: /backup is not mounted" >&2; exit 1; }
mkdir -p "$ROOT"

mysqldump --defaults-extra-file="$CNF" --single-transaction --source-data=2 \
  --routines --events --all-databases | gzip > "$FILE.partial"

# A complete dump ends with this line
LAST=$(gzip -dc "$FILE.partial" | tail -n 1)
[[ "$LAST" == "-- Dump completed"* ]] || { echo "ERROR: dump is not complete" >&2; exit 1; }
mv "$FILE.partial" "$FILE"

# Runs only after a good dump, and only touches files this script made
find "$ROOT" -maxdepth 1 -type f -name 'full-*.sql.gz' -mtime +"$KEEP_DAYS" -delete
echo "OK: $FILE"
```

```text title="Expected output"
OK: /backup/mysql/full-2026-12-29-0100.sql.gz
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

- To go back to a point in time, you also need copies of the [binary logs](backup-restore.md)
- Copy the dumps to another place, and test a restore
- Get an alert when the script fails **and** when it doesn't run at all

## Replication Lag Monitor

```bash
#!/bin/bash
# Run on a replica (MySQL 8.0.22+, not MariaDB). Alerts if replication is late, stopped or can't be read.
# Store the monitor login in this file (mode 600), under [client]
CNF=/etc/mysql/monitor.cnf
MAX_LAG=30

alert() {
  echo "CRITICAL: $1 on $(hostname)"
  echo "CRITICAL: $1 on $(hostname)" | mail -s "MySQL Replication Alert" dba@example.com
  exit 2
}

STATUS=$(mysql --defaults-extra-file="$CNF" -e "SHOW REPLICA STATUS\G") \
  || alert "Cannot read replication status"
[ -n "$STATUS" ] || alert "Replication is not configured"

# Multi-source replicas return one row per channel, so check every row
IO=$(awk '$1=="Replica_IO_Running:"{print $2}' <<< "$STATUS")
SQL=$(awk '$1=="Replica_SQL_Running:"{print $2}' <<< "$STATUS")
LAGS=$(awk '$1=="Seconds_Behind_Source:"{print $2}' <<< "$STATUS")
[ -n "$IO" ] && [ -n "$SQL" ] && [ -n "$LAGS" ] || alert "Replication status is incomplete"
grep -qvx 'Yes' <<< "$IO"  && alert "Replica I/O thread is not running"
grep -qvx 'Yes' <<< "$SQL" && alert "Replica SQL thread is not running"
for LAG in $LAGS; do
  [[ "$LAG" =~ ^[0-9]+$ ]] || alert "Replication lag is unknown ($LAG)"
  [ "$LAG" -le "$MAX_LAG" ] || alert "Replication lag is ${LAG}s"
done
echo "OK: replication running"
```


```text title="Expected output"
OK: replication running
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## Table Sizes

```sql
SELECT table_schema, table_name,
       round((data_length + index_length) / 1024 / 1024) AS size_mb, table_rows
FROM information_schema.tables
WHERE table_type = 'BASE TABLE'
ORDER BY data_length + index_length DESC LIMIT 20;
```

Sizes and row counts are estimates.

## Slow Queries

This needs Percona Toolkit. Run it on another server, because it can use a lot of CPU:

```bash
pt-query-digest --since 7d <copy_of_slow_log> > slow-report.txt
```

```text title="Expected output"
(no output: the report is in slow-report.txt)
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

The report can contain real data from the queries, so protect it.

## Unused Indexes

```sql
SELECT object_schema, object_name, index_name FROM sys.schema_unused_indexes;
```

**Don't drop an index because of this list alone.** The counts start again when MySQL restarts, and each replica keeps its own. Some indexes are only needed for month-end jobs.

First hide the index, and wait to see if anything gets slower:

```sql
ALTER TABLE <table> ALTER INDEX <index> INVISIBLE;
```

To undo it, use `VISIBLE`. MySQL still keeps a hidden index up to date, so this is safe to undo quickly.

## Connection Trend

```bash
mysql --defaults-extra-file=/etc/mysql/monitor.cnf -Nse \
  "SELECT now(), variable_value FROM performance_schema.global_status
   WHERE variable_name = 'Threads_connected'" >> "$HOME/mysql-connections.log"
```

```text title="Expected output"
(no output: one line is added to the file)
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## Verify

- The newest dump has today's date, and its name doesn't end in `.partial`
- A test alert reached the right people
- Each report matches what you see in `mysql`

## See also

- [MySQL — Procedures](procedures.md)
- [MySQL — Backup and restore](backup-restore.md)
- [MySQL — Health checks](health-checks.md)
