---
tags:
  - linux
  - operations
description: "PostgreSQL health checks: pg_stat_replication, pg_stat_activity, pg_stat_bgwriter, replication lag queries, and bloat monitoring with pg_bloat_check."
---
# PostgreSQL — Health Checks

<div class="kb-summary">
PostgreSQL health checks: `pg_stat_replication`, `pg_stat_activity`, `pg_stat_bgwriter`, replication lag queries, and bloat monitoring with `pg_bloat_check`.

*Applies to: RHEL / Ubuntu LTS*
</div>

## Before you begin

- **Access:** root or sudo-capable account on target hosts
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

Run every morning to confirm the instance is healthy before business hours.

```bash
# 1. Service up
systemctl status postgresql

# 2. Connectivity
psql -U postgres -c "SELECT 1 AS alive;"

# 3. Active connections vs max
psql -U postgres -c "SELECT count(*) AS active, (SELECT setting::int FROM pg_settings WHERE name='max_connections') AS max FROM pg_stat_activity WHERE state != 'idle';"

# 4. Blocking queries (anything waiting > 5 min)
psql -U postgres -c "SELECT pid, usename, state, wait_event_type, wait_event, now() - pg_stat_activity.query_start AS duration, query FROM pg_stat_activity WHERE state != 'idle' AND (now() - pg_stat_activity.query_start) > interval '5 minutes';"

# 5. Replication lag (replica only)
# replay_lag also grows while the primary is idle. Zero rows here means it is not streaming.
psql -U postgres -c "SELECT now() - pg_last_xact_replay_timestamp() AS replay_lag;"
psql -U postgres -c "SELECT status FROM pg_stat_wal_receiver;"

# 6. WAL / disk space (the slot query runs on the primary only)
df -h /var/lib/postgresql
psql -U postgres -c "SELECT slot_name, active, pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn) AS lag_bytes FROM pg_replication_slots;"
```


```text title="Expected output"
● postgresql.service - PostgreSQL Database Server
     Loaded: loaded (/lib/systemd/system/postgresql.service; enabled; vendor preset: enabled)
     Active: active (running) since Mon 2024-01-15 14:32:18 UTC; 2 days ago
       Docs: https://www.postgresql.org/docs/
    Process: 2847 ExecStart=/usr/lib/postgresql/15/bin/pg_ctl -D /var/lib/postgresql/15/main -l /var/log/postgresql/postgresql-15-main.log start (code=exited, status=0/SUCCESS)
   Main PID: 2851 (postgres)
      Tasks: 28 (limit: 4915)
     Memory: 487.3M
        CPU: 18m 42s
     CGroup: /system.slice/postgresql.service
             ├─2851 /usr/lib/postgresql/15/bin/postgres -D /var/lib/postgresql/15/main -c config_file=/etc/postgresql/15/main/postgresql.conf
             └─2863 postgres: checkpointer

 alive
-------
     1
(1 row)

 active | max
--------+-----
      8 | 100
(1 row)

 pid | usename | state  | wait_event_type | wait_event | duration | query
-----+---------+--------+-----------------+------------+----------+-------
(0 rows)

 replay_lag
------------
 00:00:00.234
(1 row)

Filesystem     Size  Used Avail Use% Mounted on
/dev/sda2       50G   12G   35G  26% /var/lib/postgresql

 slot_name | active | lag_bytes
-----------+--------+-----------
 replica_1 | t      |    245760
(1 row)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `psql: error: connection to server at "localhost" (127.0.0.1), port 5432 failed: FATAL: role "postgres" does not exist` | Create the postgres role with `sudo -u postgres createuser postgres` or verify the role exists with `psql -U postgres -l`. |
    | `psql: error: FATAL: Ident authentication failed for user "postgres"` | Run the command as the `postgres` OS user: `sudo -u postgres psql`. Do not use `trust`: it lets local users connect as any database user, including superusers, without a password. |
    | `could not translate host name "localhost" to address: Name or service not known` | Ensure PostgreSQL is listening on localhost by checking `listen_addresses = 'localhost'` in `postgresql.conf` and restart with `systemctl restart postgresql`. |
**Pass criteria:** service active, connectivity returns `1`, no sessions blocked >5 min, replication lag <30s, disk <80%, no inactive replication slots with large lag.

---

## Database — Daily Health Check

![Database — Daily Health Check](../../../../assets/compute-linux-postgresql-hc-database-daily-health-check.svg)

```bash
# PostgreSQL
systemctl status postgresql
psql -U postgres -c "SELECT version();"
psql -U postgres -c "SELECT pg_is_in_recovery();"  # true = standby

# MySQL / MariaDB
systemctl status mysqld
mysql -u root -e "SHOW STATUS LIKE 'Uptime';"
mysql -u root -e "SHOW STATUS LIKE 'Threads_connected';"

# SQL Server
systemctl status mssql-server   # Linux
# Windows:
Get-Service -Name MSSQLSERVER
```

```sql
-- Instance uptime
SELECT sqlserver_start_time FROM sys.dm_os_sys_info;

-- Active sessions and blocking
SELECT session_id, status, blocking_session_id, wait_type, wait_time/1000 AS wait_sec, text
FROM sys.dm_exec_requests
CROSS APPLY sys.dm_exec_sql_text(sql_handle)
WHERE status != 'background'
ORDER BY wait_time DESC;

-- Database file sizes and free space
-- Run this in each database: FILEPROPERTY only works for the current one
SELECT DB_NAME() AS db_name, name, type_desc,
       size / 128.0 AS size_mb,
       FILEPROPERTY(name, 'SpaceUsed') / 128.0 AS used_mb
FROM sys.database_files;

-- AG replica health (Always On)
SELECT ag.name, ar.replica_server_name, rs.connected_state_desc, rs.synchronization_health_desc
FROM sys.dm_hadr_availability_replica_states rs
JOIN sys.availability_replicas ar ON rs.replica_id = ar.replica_id
JOIN sys.availability_groups ag ON ar.group_id = ag.group_id;
```
```bash
# PostgreSQL
psql -h <host> -U <user> -d <dbname> -c "SELECT 1 AS alive;"

# MySQL
mysql -h <host> -u <user> -p<pass> -e "SELECT 1 AS alive;"

# SQL Server
sqlcmd -S <host> -U <user> -P <pass> -Q "SELECT 1 AS alive"

# Port reachability
nc -zv <db-host> 5432    # PostgreSQL
nc -zv <db-host> 3306    # MySQL
nc -zv <db-host> 1433    # SQL Server
```


```text title="Expected output"
alive
-------
      1
(1 row)

+-------+
| alive |
+-------+
|     1 |
+-------+

(1 rows affected)

Connection to db-prod-01.internal 5432 port [tcp/postgresql] succeeded!
Connection to db-prod-02.internal 3306 port [tcp/mysql] succeeded!
Connection to db-prod-03.internal 1433 port [tcp/mssql] succeeded!
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `psql: error: could not translate host name "<host>" to address: Name or service not known` | Replace `<host>` with the actual database hostname or IP address. |
    | `Access denied for user '<user>'@'<host>' (using password: YES)` | Verify the username and password are correct, or check that the user has connection privileges from that host. |
    | `nc: connect to <db-host> port 1433 (tcp) failed: Connection refused` | Confirm the database service is running and listening on that port, or check firewall rules blocking the connection. |
## Database — Capacity Monitoring

![Database — Capacity Monitoring](../../../../assets/compute-linux-postgresql-hc-database-capacity-monitoring.svg)

```sql
-- Database sizes
SELECT datname AS database,
       pg_size_pretty(pg_database_size(datname)) AS size
FROM pg_database ORDER BY pg_database_size(datname) DESC;

-- Table sizes (top 20)
SELECT schemaname, tablename,
       pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS total_size
FROM pg_tables
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC
LIMIT 20;

-- Index sizes
SELECT indexrelname,
       pg_size_pretty(pg_relation_size(indexrelid)) AS index_size
FROM pg_indexes
ORDER BY pg_relation_size(indexrelid) DESC LIMIT 20;
```

```bash
# Database data directories
df -h /var/lib/postgresql /var/lib/mysql /var/opt/mssql

# inode usage (log files can exhaust inodes before disk is full)
df -i /var/lib/postgresql

# Identify large files
du -sh /var/lib/postgresql/data/*
du -sh /var/lib/mysql/*

# WAL / binary log space (PostgreSQL)
du -sh /var/lib/postgresql/data/pg_wal/

# MySQL binary logs
du -sh /var/lib/mysql/mysql-bin.*
mysql -u root -e "SHOW BINARY LOGS;"
```

```text title="Expected output"
Filesystem     Size  Used Avail Use% Mounted on
/dev/sda1       500G  387G  113G  78% /var/lib/postgresql
/dev/sdb1       250G  198G   52G  79% /var/lib/mysql
/dev/sdc1       100G   45G   55G  45% /var/opt/mssql

Filesystem     Inodes IUsed IFree IUse% Mounted on
/dev/sda1     32768000 2847291 29920709    9%

4.2G	/var/lib/postgresql/data/base
2.8G	/var/lib/postgresql/data/global
1.1G	/var/lib/postgresql/data/pg_wal
892M	/var/lib/postgresql/data/pg_xact

18G	/var/lib/mysql/ibdata1
7.3G	/var/lib/mysql/mysql
2.1G	/var/lib/mysql/performance_schema

1.1G	/var/lib/postgresql/data/pg_wal/

du: cannot access '/var/lib/mysql/mysql-bin.*': No such file or directory

+------------------+----------+
| Log_name         | File_size|
+------------------+----------+
| mysql-bin.000087 | 536870912|
| mysql-bin.000088 | 536870912|
| mysql-bin.000089 | 268435456|
+------------------+----------+
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `du: cannot access '/var/lib/mysql/mysql-bin.*': No such file or directory` | Verify MySQL binary logging is enabled with `SHOW VARIABLES LIKE 'log_bin';` and confirm the log_bin_basename path. |
    | `ERROR 1045 (28000): Access denied for user 'root'@'localhost'` | Add `-p` flag to prompt for password or use a user with SUPER privilege: `mysql -u root -p -e "SHOW BINARY LOGS;"`. |
```bash
# Weekly snapshots — capture to track growth
psql -U postgres -Atc "SELECT pg_database_size('mydb');" >> /var/log/db-size-mydb.log

# Simple growth rate from log
awk 'NR>1{print ($1-prev)/1024/1024 " MB added since last check"; prev=$1} NR==1{prev=$1}' /var/log/db-size-mydb.log
```
```sql
-- PostgreSQL: reclaim dead tuple space
VACUUM ANALYZE <schema>.<table>;
-- Full reclaim: blocks all reads and writes until it finishes, and needs free space for a
-- full copy of the table. Do not use it when the disk is nearly full.
VACUUM FULL <schema>.<table>;

-- PostgreSQL: find unused indexes (check every replica, and keep unique/primary key indexes)
SELECT indexrelname, idx_scan FROM pg_stat_user_indexes
WHERE idx_scan = 0 ORDER BY pg_relation_size(indexrelid) DESC;

-- MySQL: purge old binary logs
-- First confirm every replica (including stopped ones) and point-in-time recovery no longer need them
PURGE BINARY LOGS BEFORE DATE_SUB(NOW(), INTERVAL 7 DAY);

-- SQL Server: shrink log file (use sparingly — not routine maintenance)
USE mydb;
DBCC SHRINKFILE (mydb_log, 1024);  -- 1024 MB target
```

## Database — Replication Check

![Database — Replication Check](../../../../assets/compute-linux-postgresql-hc-database-replication-check.svg)

```sql
-- On PRIMARY: show connected replicas and lag
SELECT client_addr, application_name, state,
       sent_lsn, write_lsn, flush_lsn, replay_lsn,
       (sent_lsn - replay_lsn) AS replication_lag_bytes,
       sync_state
FROM pg_stat_replication;

-- On STANDBY: confirm it is a replica and check lag
SELECT pg_is_in_recovery() AS is_standby;
SELECT now() - pg_last_xact_replay_timestamp() AS replay_lag;
SELECT pg_last_wal_receive_lsn(), pg_last_wal_replay_lsn();

-- Replication slots — check for inactive slots holding WAL
SELECT slot_name, active, restart_lsn, pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn) AS lag_bytes
FROM pg_replication_slots;
```

```bash
# Quick one-liner — show lag and thread status (MySQL)
# MariaDB: run SHOW SLAVE STATUS and look for the Slave_* fields instead.
mysql -u root -e "SHOW REPLICA STATUS\G" | grep -E "Replica_(IO|SQL)_Running:|Seconds_Behind|Last_(IO|SQL)_Error"
```
```sql
-- Check GTID position on replica vs primary
SHOW VARIABLES LIKE 'gtid_mode';
SELECT @@GLOBAL.gtid_executed;
SELECT @@GLOBAL.gtid_purged;
-- Compare GTID sets between primary and replica to calculate drift
```
```sql
-- Replica synchronization health
SELECT ag.name AS ag_name,
       ar.replica_server_name,
       rs.role_desc,
       rs.connected_state_desc,
       rs.synchronization_health_desc
FROM sys.dm_hadr_availability_replica_states rs
JOIN sys.availability_replicas ar ON rs.replica_id = ar.replica_id
JOIN sys.availability_groups ag ON ar.group_id = ag.group_id;

-- Database-level lag
SELECT drs.database_id, DB_NAME(drs.database_id) AS db_name,
       drs.synchronization_state_desc,
       drs.log_send_queue_size AS send_queue_kb,
       drs.redo_queue_size AS redo_queue_kb,
       drs.last_commit_time
FROM sys.dm_hadr_database_replica_states drs;
```
```bash
# PostgreSQL — compare row counts between primary and replica
psql -h <primary-host> -U postgres -c "SELECT relname, n_live_tup FROM pg_stat_user_tables ORDER BY relname;" > /tmp/primary-counts.txt
psql -h <standby-host> -U postgres -c "SELECT relname, n_live_tup FROM pg_stat_user_tables ORDER BY relname;" > /tmp/standby-counts.txt
diff /tmp/primary-counts.txt /tmp/standby-counts.txt

# MySQL — pt-table-checksum (Percona Toolkit)
pt-table-checksum --host=<primary> --user=root --password=<pass> --databases=<dbname>
# Then on replica:
pt-table-sync --sync-to-master h=<replica>,u=root,p=<pass> --print  # --execute to fix
```
```sql
-- Check error
SHOW REPLICA STATUS\G
-- WARNING: skipping an event can leave the replica with different data.
-- Find the cause first. Rebuild the replica if you are not sure.
-- This method does not work with GTIDs on. See:
-- https://dev.mysql.com/doc/refman/8.4/en/replication-administration-skip.html
STOP REPLICA;
SET GLOBAL sql_replica_skip_counter = 1;
START REPLICA;
SHOW REPLICA STATUS\G
```
```bash
# If replay lag is huge and WAL is no longer available on primary,
# rebuild the replica from a fresh base backup
pg_basebackup -h <primary-host> -U replication -D /var/lib/postgresql/data-new -P -R
# -R creates standby.signal and adds the connection settings (PostgreSQL 12+)
```


```text title="Expected output"
pg_basebackup: initiating base backup, waiting for checkpoint to complete
pg_basebackup: checkpoint completed
24601/24601 kB (100%), 1/1 tablespace
NOTICE:  pg_basebackup: base backup completed
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `pg_basebackup: could not connect to server: FATAL:  no pg_hba.conf entry for replication connection from "10.45.12.8" user "replication"` | Add a replication entry to pg_hba.conf on the primary (e.g., `host replication replication 10.45.12.0/24 md5`) and reload PostgreSQL. |
    | `pg_basebackup: error: directory "/var/lib/postgresql/data-new" exists but is not empty` | Remove or rename the target directory before running pg_basebackup, or use a different path. |
    | `pg_basebackup: error: could not get exclusive lock on file "/var/lib/postgresql/data-new/backup_label"` | Ensure the target directory is owned by the postgres user with correct permissions (755) and no other PostgreSQL process is accessing it. |
---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Postgresql — Procedures](../procedures/)
- [Postgresql — CLI Reference](../cli-reference/)
- [Postgresql — Common Issues](../../troubleshooting/common-issues/)
