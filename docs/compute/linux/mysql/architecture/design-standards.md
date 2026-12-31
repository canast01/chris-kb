---
tags:
  - architecture
  - linux
  - mysql
description: "Design MySQL: choose high availability, memory, disks, table rules and a backup method."
---
# MySQL / MariaDB — Design Standards

<div class="kb-summary">
How to choose high availability, memory, disks, table rules and backup for a new MySQL server.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Who does\nthe failover?" {shape: diamond}
r: "Replication"
c: "InnoDB Cluster\n(3 or more servers)"
m: "Managed service"
q -> r: "a person"
q -> c: "software"
q -> m: "the cloud\nprovider"
```

## Before you begin

Agree on these with the application's owner first:

- How much data can you lose, and how long can it be down?
- Is it MySQL or MariaDB, and which versions does the app support?
- Choose an **LTS** version: 8.4 or 9.7.

## High availability

| Choice | Failover | Can you lose commits? | Know this first |
|---|---|---|---|
| Asynchronous replication | By hand | **Yes**, the last ones | The default. Simple |
| Semisynchronous replication | By hand | Less likely | **If no replica answers in time (10 seconds by default), it goes back to asynchronous by itself** |
| InnoDB Cluster | Automatic | Not after a commit that most servers have accepted, unless you lose most of the servers | Three servers or more, InnoDB tables with a primary key, and a fast network |

- **InnoDB Cluster needs a majority.** With three servers, you can lose one. If two fail, the last one stops accepting changes.
- Run it in **single-primary** mode. It's the default, and most apps expect it.
- Apps connect through **MySQL Router**, which finds the primary.
- For MariaDB, the choice is Galera Cluster. It also needs three servers, InnoDB and primary keys.
- **Fence the old primary before you promote a replica by hand.** Two servers that both accept changes are hard to join again.

## Memory and important settings

| Setting | Default | Start with | Why |
|---|---|---|---|
| `innodb_buffer_pool_size` | 128 MB | 50–75% of memory on a dedicated server | The most important setting. Leave room for connections and the operating system |
| `innodb_flush_log_at_trx_commit` | 1 | **Keep 1** | Other values can lose about a second of commits in a crash |
| `sync_binlog` | 1 | **Keep 1** | Other values can lose binary log entries, and replicas then differ |
| `max_connections` | 151 | What the app really needs | Every connection uses memory. Use a pool in the app |

Measure with your own work, then change one setting at a time.

## Disks

- Use fast storage (SSD) that **really** writes to disk when asked.
- Give `/var/lib/mysql` its own volume, so a full disk elsewhere doesn't stop the database.
- Plan space for the binary logs. They're kept for **30 days** by default (`binlog_expire_logs_seconds`).

## Tables

- **Every table needs a primary key.** Replication is slow without one, and InnoDB Cluster refuses changes to such tables.
- Use the character set `utf8mb4`. The old `utf8` in MySQL can't store all characters, such as emoji.
- `TIMESTAMP` ends in **January 2038** and changes with the time zone. `DATETIME` does neither, so write down which time zone you store. UTC is the simplest.
- Choose one naming style, for example lowercase with underscores. On Linux, **table names are case-sensitive** by default.

## Backup

| Method | Good for |
|---|---|
| `mysqldump --single-transaction` | Small databases, and moving data. Restores slowly |
| Percona XtraBackup | Large MySQL databases. Use the XtraBackup version that matches your MySQL version |
| Binary logs, copied to another place | Going back to an exact time, **together with** a full backup |

How often you copy the binary logs decides how much you can lose. Keep a copy away from the server, and **test a restore** on a schedule.

## Verify

```sql
SELECT @@version, @@innodb_buffer_pool_size/1024/1024/1024 AS buffer_pool_gb,
       @@innodb_flush_log_at_trx_commit, @@sync_binlog, @@gtid_mode, @@max_connections;

-- tables without a primary key: this must return nothing
SELECT t.table_schema, t.table_name
FROM information_schema.tables t
LEFT JOIN information_schema.table_constraints c
  ON c.table_schema = t.table_schema AND c.table_name = t.table_name
 AND c.constraint_type = 'PRIMARY KEY'
WHERE t.table_type = 'BASE TABLE' AND c.constraint_name IS NULL
  AND t.table_schema NOT IN ('mysql','sys','performance_schema','information_schema');
```

Then **test a failover and a restore** before production. Nothing here was run on a production server.

Sources: [semisynchronous replication](https://dev.mysql.com/doc/refman/8.4/en/replication-semisync.html),
[Group Replication requirements](https://dev.mysql.com/doc/refman/8.4/en/group-replication-requirements.html),
[InnoDB Cluster](https://dev.mysql.com/doc/mysql-shell/8.4/en/mysql-innodb-cluster.html),
[InnoDB settings](https://dev.mysql.com/doc/refman/8.4/en/innodb-parameters.html),
[date and time types](https://dev.mysql.com/doc/refman/8.4/en/datetime.html),
[Galera limits](https://mariadb.com/kb/en/mariadb-galera-cluster-known-limitations/),
[Percona XtraBackup](https://docs.percona.com/percona-xtrabackup/8.4/)

---

## See also

- [MySQL — How It Works](how-it-works.md)
- [MySQL — Integrations](integrations.md)
- [MySQL — Backup and Restore](../operations/backup-restore.md)
