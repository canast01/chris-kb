---
tags:
  - linux
  - operations
description: "MySQL CLI reference — mysql client, mysqladmin, mysqldump, mysqlcheck, mysqlbinlog, and Percona pt-* tool quick reference."
---
# MySQL / MariaDB — CLI Reference

<div class="kb-summary">
MySQL CLI reference — mysql client, mysqladmin, mysqldump, mysqlcheck, mysqlbinlog, and Percona pt-* tool quick reference.

*Applies to: RHEL / Ubuntu LTS*
</div>
![MySQL / MariaDB — CLI Reference](../../../../assets/compute-linux-mysql-operations-cli-reference.svg)

## Before you begin

- **Access:** root or sudo-capable account on target hosts
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## mysql client

```bash
# Connect
mysql -h <host> -u <user> -p<password> <database>
mysql -u root -p                          # interactive, prompt for password
mysql -u root -p -e "SHOW DATABASES;"    # one-liner

# Useful session variables
SET SESSION long_query_time = 0;          # capture all queries in slow log
SHOW PROCESSLIST;                         # active connections
SHOW FULL PROCESSLIST;                    # full query text
KILL <process_id>;                        # kill a blocking query
```

## mysqladmin

```bash
mysqladmin -u root -p status              # uptime, queries/sec, threads
mysqladmin -u root -p extended-status     # all status variables
mysqladmin -u root -p variables           # all config variables
mysqladmin -u root -p flush-logs          # rotate logs
mysqladmin -u root -p processlist         # same as SHOW PROCESSLIST
mysqladmin -u root -p ping                # quick reachability check
```

## mysqldump

!!! danger "Restore command removed: it wrote over the live database"
    It was in the same block as the backup commands, so pasting it all loaded the new backup over the live database. Protect the current database and check the whole backup first. Restore to a **new** database, and stop at the first error. Have the data owner check it, and get approval before you switch to it. This is a general safety rule, not a vendor procedure.

```bash
# Full DB dump (InnoDB consistent snapshot)
mysqldump -u root -p --single-transaction --routines --triggers --all-databases > full.sql

# Single database
mysqldump -u root -p --single-transaction mydb > mydb.sql

# Compressed
mysqldump -u root -p --single-transaction mydb | gzip > mydb_$(date +%F).sql.gz

```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR 1064 (42000) at line 156: You have an error in your SQL syntax` | **Stop. Don't force past errors.** That can leave the database only partly restored. Keep the current data, check the backup and both MySQL versions, then try again in a **new** database. |

## mysqlcheck

```bash
mysqlcheck -u root -p --all-databases     # check all tables
mysqlcheck -u root -p --optimize mydb     # reclaim fragmented space
mysqlcheck -u root -p --repair mydb       # repair MyISAM corruption
```

## mysqlbinlog

```bash
# View binlog events
mysqlbinlog /var/lib/mysql/mysql-bin.000001 | less

# PITR: apply binlog from specific time
mysqlbinlog --start-datetime="2026-06-08 10:00:00" \
            --stop-datetime="2026-06-08 10:30:00" \
            /var/lib/mysql/mysql-bin.000001 | mysql -u root -p
```

## Percona Toolkit

```bash
pt-query-digest /var/log/mysql/slow.log   # analyse slow query log
pt-table-checksum --host=primary --user=root   # verify replica consistency
pt-online-schema-change                   # non-blocking ALTER TABLE
pt-kill --busy-time 300 --kill            # kill queries running > 5 min
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Mysql — Procedures](../procedures/)
- [Mysql — Scripts](../scripts/)
- [Mysql — Health Checks](../health-checks/)
