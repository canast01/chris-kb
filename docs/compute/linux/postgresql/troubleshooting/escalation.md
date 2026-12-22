---
tags:
  - linux
  - troubleshooting
search:
  boost: 1.5
description: "How to escalate PostgreSQL issues to vendor support (EDB, Percona, or Crunchy Data): what data to collect, how to capture pg_stat_activity and WAL state..."
---
# PostgreSQL — Escalation

<div class="kb-summary">
How to escalate PostgreSQL issues to vendor support (EDB, Percona, or Crunchy Data): what data to collect, how to capture pg_stat_activity and WAL state, step-by-step case creation, and the escalation path when progress stalls.

*Applies to: PostgreSQL 14 / 15 / 16 on RHEL / Ubuntu LTS*
</div>
![PostgreSQL — Escalation](../../../../assets/compute-linux-postgresql-troubleshooting-escalation.svg)




---

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
when_to_escalate_immediately: "When to Escalate Immediately" {shape: rectangle}
preescalation_selfcheck: "Pre-Escalation Self-Check" {shape: rectangle}
stepbystep_data_collection: "Step-by-Step Data Collection" {shape: rectangle}
how_to_open_the_case: "How to Open the Case" {shape: rectangle}
escalation_path: "Escalation Path" {shape: rectangle}
what_not_to_do: "What NOT to Do" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> when_to_escalate_immediately: investigate
symptom -> preescalation_selfcheck: investigate
symptom -> stepbystep_data_collection: investigate
symptom -> how_to_open_the_case: investigate
symptom -> escalation_path: investigate
symptom -> what_not_to_do: investigate
when_to_escalate_immediately -> resolution
preescalation_selfcheck -> resolution
stepbystep_data_collection -> resolution
how_to_open_the_case -> resolution
escalation_path -> resolution
what_not_to_do -> resolution
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- **Access required:** `postgres` OS user or `sudo` access; PostgreSQL superuser role; vendor support account at your PostgreSQL support provider (EDB, Percona, or Crunchy Data)
- **Do NOT restart the postmaster** when a PANIC entry is in the log without DBA guidance — a restart may overwrite shared memory state that is needed to diagnose the corruption
- **Do NOT delete WAL files** manually — WAL files are the transaction journal; deleting them causes data loss and makes the cluster unrecoverable without a full restore
- **Do NOT cancel long-running transactions** during a lock wait incident without DBA review — the blocking transaction may be in a state where cancellation causes a partial rollback that takes longer than the original transaction

---

## When to Escalate Immediately

Escalate to DBA on-call and open a vendor support case without delay for any of these:

- **Postmaster down** — `systemctl status postgresql` shows failed; `pg_isready` returns error
- **PANIC in error log** — indicates data corruption or unrecoverable error; do not restart without DBA
- **Lock wait chain > 10 minutes** with application impact; applications timing out
- **Disk > 90%** on PGDATA directory or WAL volume — writes failing or about to fail
- **XID wraparound imminent** — log message: `database with OID XXXXX must be vacuumed within X transactions`
- **Replication slot lag > 10 GB** — slot is retaining WAL and filling the disk
- **Connection exhaustion** — `FATAL: remaining connection slots are reserved for non-replication superuser connections`

---

## Pre-Escalation Self-Check

Run these before opening the case.

| Check | Command | Expected result |
|---|---|---|
| PostgreSQL version | `psql -c "SELECT version();"` | Note full version |
| Service status | `systemctl status postgresql` or `pg_isready` | Running / accepting connections |
| Active connections | `psql -c "SELECT count(*) FROM pg_stat_activity;"` | Below `max_connections` |
| Lock waits | `psql -c "SELECT count(*) FROM pg_locks WHERE NOT granted;"` | Zero |
| Replication lag | `psql -c "SELECT * FROM pg_stat_replication;"` | `sent_lsn` close to `write_lsn` |
| Disk space | `df -h $PGDATA` | Below 80% used |
| WAL volume | `df -h` on pg_wal or pg_xlog partition | Below 80% used |
| Autovacuum running | `psql -c "SELECT count(*) FROM pg_stat_activity WHERE query LIKE 'autovacuum%';"` | > 0 (autovacuum active) |
| Error log recent | `tail -50 /var/log/postgresql/postgresql-*.log` | No PANIC or FATAL entries |

---

## Step-by-Step Data Collection

### 1. Get the PostgreSQL version and configuration

```bash
# Version
psql -U postgres -c "SELECT version();"

# Key configuration parameters
psql -U postgres -c "SHOW ALL;" > /tmp/pg-config-$(date +%Y%m%d).txt

# Data directory and log path
psql -U postgres -c "SHOW data_directory; SHOW log_directory;"
```

### 2. Save the PostgreSQL error log

```bash
# Log directory (varies by distribution)
# RHEL: /var/lib/pgsql/<version>/data/log/ or /var/log/postgresql/
# Ubuntu: /var/log/postgresql/postgresql-<version>-main.log

# Save last 500 lines
sudo tail -500 /var/log/postgresql/postgresql-*.log > /tmp/pg-error-$(date +%Y%m%d%H%M).log

# Search for PANIC and FATAL entries (the critical ones)
grep -E "PANIC|FATAL|ERROR" /tmp/pg-error-$(date +%Y%m%d%H%M).log | tail -100
```

### 3. Capture active sessions and lock waits

```bash
# Active sessions with duration and query
psql -U postgres << 'SQL' > /tmp/pg-activity-$(date +%Y%m%d%H%M).txt
SELECT pid, usename, application_name, client_addr, state,
       now() - query_start AS query_duration,
       wait_event_type, wait_event,
       LEFT(query, 200) AS query_text
FROM pg_stat_activity
WHERE state != 'idle'
ORDER BY query_duration DESC NULLS LAST;
SQL

# Lock waits (sessions blocked waiting for a lock)
psql -U postgres << 'SQL' >> /tmp/pg-activity-$(date +%Y%m%d%H%M).txt
SELECT blocked.pid AS blocked_pid,
       blocked.query AS blocked_query,
       blocking.pid AS blocking_pid,
       blocking.query AS blocking_query,
       now() - blocked.query_start AS wait_duration
FROM pg_stat_activity AS blocked
JOIN pg_stat_activity AS blocking
  ON blocking.pid = ANY(pg_blocking_pids(blocked.pid))
WHERE NOT blocked.granted;
SQL
```

### 4. Capture replication state (if primary with replicas)

```bash
# On the primary server
psql -U postgres << 'SQL' > /tmp/pg-replication-$(date +%Y%m%d%H%M).txt
SELECT client_addr, state, sent_lsn, write_lsn, flush_lsn, replay_lsn,
       pg_wal_lsn_diff(sent_lsn, replay_lsn) AS lag_bytes,
       sync_state
FROM pg_stat_replication;

-- Replication slots (check for stuck slots filling WAL)
SELECT slot_name, plugin, slot_type, active, restart_lsn,
       pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn) AS lag_bytes
FROM pg_replication_slots;
SQL
```

### 5. Capture disk usage and vacuum state

```bash
# Disk space on PGDATA and WAL
df -h $PGDATA
df -h  # full disk picture

# Autovacuum status (tables with high dead tuple counts)
psql -U postgres << 'SQL' > /tmp/pg-vacuum-$(date +%Y%m%d).txt
SELECT schemaname, relname, n_live_tup, n_dead_tup,
       round(n_dead_tup::numeric / NULLIF(n_live_tup + n_dead_tup, 0) * 100, 1) AS dead_pct,
       last_autovacuum, last_autoanalyze
FROM pg_stat_user_tables
ORDER BY n_dead_tup DESC
LIMIT 20;
SQL

# XID wraparound distance (tables needing freeze)
psql -U postgres << 'SQL' >> /tmp/pg-vacuum-$(date +%Y%m%d).txt
SELECT datname, age(datfrozenxid) AS xid_age,
       2147483647 - age(datfrozenxid) AS xids_remaining
FROM pg_database
ORDER BY age(datfrozenxid) DESC;
SQL
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Disk space on PGDATA is critically low (>95% used)` | Add storage and find what is using the space (WAL, replication slots, temporary files or logs). Do not run `VACUUM FULL`: it needs space for a full copy of each table and blocks access. Never delete WAL files by hand. |

### 6. Write the timeline

```text
PostgreSQL version: 16.2 (Ubuntu 16.2-1.pgdg22.04+1)
Host: db-prod-01.corp.local (Ubuntu 22.04, 64 GB RAM)
Role: Primary; 2 streaming replicas (db-prod-02 standby, db-prod-03 standby)
PGDATA: /var/lib/postgresql/16/main/
Issue first observed: 2026-06-14 12:00 UTC
Last confirmed healthy: 2026-06-14 10:00 UTC
Changes in 24h before the issue:
  - 10:00: nightly maintenance job ran; included ALTER TABLE orders ADD COLUMN
  - 12:00: application reports connection timeouts from app servers
  - 12:05: pg_stat_activity: 150 sessions in state "idle in transaction" for > 30 min
  - 12:10: pg_locks: 80 sessions blocked waiting for lock on "orders" table
Steps already taken:
  - Identified head blocker: PID 12345, idle in transaction since 10:00 UTC
  - Did NOT cancel the blocking session (awaiting DBA review)
  - Did NOT restart PostgreSQL
Blast radius: All writes to "orders" table blocked; e-commerce checkout halted; 500 users affected
```

---

## How to Open the Case

### EDB (EnterpriseDB) — EDB Postgres Advanced Server / EDB community support

1. Go to **support.enterprisedb.com** and sign in with your EDB customer account.
2. Click **Open a Case** → select **PostgreSQL** or **EDB Postgres Advanced Server**.
3. Set severity based on impact (Critical/High/Medium/Low).
4. Attach: error log, pg_stat_activity output, replication state, timeline.
5. For Critical: call EDB support — phone number is in your contract portal.

### Percona — PostgreSQL support

1. Go to **customers.percona.com** and sign in.
2. Click **Open a Ticket** → select **PostgreSQL**.
3. Set severity: P1 (down), P2 (degraded), P3 (non-critical).
4. Attach: error log, pg_stat_activity output, replication state, timeline.
5. For P1: Percona provides 24×7 response.

### Crunchy Data — PostgreSQL support

1. Go to **access.crunchydata.com** and sign in with your Crunchy customer account.
2. Open a support ticket under **PostgreSQL**.
3. Attach diagnostic data and timeline.

In all cases, include in the description:
- Full `SELECT version()` output
- OS version (`uname -a`, `cat /etc/os-release`)
- Replication topology (primary/replica count, streaming vs. logical)
- Disk state (df -h output)
- Recent changes (schema changes, upgrades, load spikes)

---

## Escalation Path

![PostgreSQL — Escalation — Diagram](../../../../assets/compute-linux-postgresql-troubleshooting-escalation-diagram.svg)

---

## What NOT to Do

| Do NOT do this | Why | What to do instead |
|---|---|---|
| Restart the postmaster when PANIC is in the log without DBA | PANIC indicates an unrecoverable state; a restart may overwrite shared memory state needed to diagnose the corruption | Preserve the current state; take a filesystem snapshot if possible; contact DBA before restart |
| Delete WAL files manually | WAL files are the transaction journal; manual deletion causes data loss and leaves the cluster unrecoverable without a full restore from backup | If WAL is filling the disk due to a stuck replication slot, confirm with the replica's owner that the slot is no longer needed, then drop it: `SELECT pg_drop_replication_slot('<slot>');` |
| Cancel long-running transactions without DBA review | The blocking transaction may be managing a large batch operation; cancellation triggers a partial rollback that could take longer than the original transaction | Report the PID to DBA; wait for DBA direction before running `SELECT pg_cancel_backend(<pid>)` |
| Run `VACUUM FULL` on large tables during a live incident | VACUUM FULL acquires an exclusive lock and rewrites the table; on large tables it can take hours, needs space for a full copy and blocks all reads and writes | For dead tuple cleanup, use regular `VACUUM ANALYZE` which is non-blocking; only use VACUUM FULL with DBA guidance |
| Manually modify files in PGDATA | PGDATA is a tightly controlled binary format; any file-level modification corrupts the cluster | All recovery operations must go through PostgreSQL tools (`pg_resetwal`, `pg_filedump`) with vendor guidance |
| Set `maintenance_work_mem` very high for VACUUM FREEZE without DBA | Can cause OOM if multiple autovacuum workers are running simultaneously | Let autovacuum manage the freeze; only manually tune with DBA review of memory constraints |

---

## Useful Commands for Case Updates

```bash
# Before you share this output, check for secrets first, then use the secure upload (as postgres user or with sudo)

# Service status
systemctl status postgresql

# Active session count and states
psql -U postgres -c "SELECT state, count(*) FROM pg_stat_activity GROUP BY state;"

# Lock waits (non-zero = blocking occurring)
psql -U postgres -c "SELECT count(*) FROM pg_locks WHERE NOT granted;"

# Replication lag (run on primary)
psql -U postgres -c "SELECT client_addr, state, pg_wal_lsn_diff(sent_lsn, replay_lsn) AS lag_bytes FROM pg_stat_replication;"

# XID wraparound distance (run on each DB)
psql -U postgres -c "SELECT datname, age(datfrozenxid) FROM pg_database ORDER BY age DESC;"

# Disk space on PGDATA and WAL
df -h $PGDATA

# Error log recent entries
tail -100 /var/log/postgresql/postgresql-*.log | grep -E "PANIC|FATAL|ERROR"
```

---

## Wraparound Emergency Procedure

If the PostgreSQL log shows "must be vacuumed within X transactions":

```bash
# Emergency VACUUM FREEZE to prevent wraparound shutdown
# Run on the AFFECTED DATABASE as postgres superuser
vacuumdb --all --freeze --analyze --echo 2>&1 | tee /tmp/vacuum-freeze-$(date +%Y%m%d).log

# Or targeted at a specific database
vacuumdb --dbname=app_prod --freeze --analyze --echo

# Monitor progress
psql -U postgres -c "SELECT datname, age(datfrozenxid) FROM pg_database ORDER BY age DESC;"
```

---

## Support SLA Reference

| Severity | Definition | Initial Response SLA |
|---|---|---|
| P1 / Critical | Postmaster down; PANIC in log; data loss; wraparound imminent | EDB/Percona: < 1 hr (24×7) |
| P2 / High | Replication broken; lock chain; disk > 90%; partial availability | EDB/Percona: < 4 hr (24×7) |
| P3 / Medium | Non-critical issue; performance degradation; workaround available | Business hours |
| P4 / Low | How-to, planning, non-urgent configuration review | Next business day |

---

## See also

- [PostgreSQL — Diagnostics](../diagnostics/)
- [PostgreSQL — Common Issues](../common-issues/)

---

## Verify resolution

- Run `systemctl status postgresql` and confirm the service is `active (running)`
- Run `SELECT count(*) FROM pg_locks WHERE NOT granted;` and confirm zero lock waits
- Run `SELECT state, count(*) FROM pg_stat_activity GROUP BY state;` and confirm no large number of sessions in `idle in transaction`
- Run `SELECT datname, age(datfrozenxid) FROM pg_database ORDER BY age DESC;` and confirm XID age is safely below the wraparound limit
- Run `df -h $PGDATA` and confirm disk usage is below 80%
- On each replica: run `SELECT * FROM pg_stat_replication;` on the primary and confirm lag is near zero
- Test the previously failing application operation and confirm it succeeds
- Monitor `pg_stat_activity` for 15 minutes to confirm lock waits do not re-form
