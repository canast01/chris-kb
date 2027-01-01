---
tags:
  - architecture
  - linux
description: "How MySQL and MariaDB store a change safely, what the memory is for, how copies to other servers work, and what can go wrong."
---
# MySQL / MariaDB — How It Works

<div class="kb-summary">
How MySQL and MariaDB store a change safely, what the memory is for, how copies to other servers work, and what can go wrong.

*Applies to: MySQL 8.4 LTS and 9.7 LTS · MariaDB 10.11, 11.4, 11.8 and 12.3*
</div>

MySQL and MariaDB started as the same product, but they have grown apart. This page says where they differ.

## What Happens When You Save Something

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "App sends COMMIT"
m: "Data changes in memory"
r: "Change is written to\nthe redo log on disk"
o: "App gets OK"
f: "Data files are updated\na little later"
a -> m
m -> r
r -> o
o -> f
```

The database says "OK" when the change is in the **redo log**, not when it's in the data files. After a crash, it reads the redo log and finishes the work. So **never delete the redo log files by hand.**

| Part | Job |
|---|---|
| Buffer pool | Keeps data and indexes in memory. The most important setting for speed |
| Redo log | Makes saved changes survive a crash |
| Undo log | Keeps old versions, for taking changes back and for others who are still reading |
| Binary log (binlog) | A list of all changes, for replicas and for restoring to a point in time |

All of this is **InnoDB**, the standard storage engine.

## Settings That Matter Most

| Setting | Default | Meaning |
|---|---|---|
| `innodb_buffer_pool_size` | 128 MB | Far too small for a real server. On a server only for the database, up to **80%** of the memory. Less if other programs run there |
| `innodb_flush_log_at_trx_commit` | 1 | **1** is safe. With 2, a power failure or a crash of the system can lose about the last second |
| `sync_binlog` | 1 | **1** is safe |
| `max_connections` | 151 | More connections need more memory. How much depends on the queries |
| Size of the redo log | Differs | MySQL: `innodb_redo_log_capacity`. MariaDB: `innodb_log_file_size` |

If the server starts to swap, the buffer pool is too big. Then everything gets slow.

Sources: [MySQL buffer pool](https://dev.mysql.com/doc/refman/8.4/en/innodb-buffer-pool.html), [MySQL settings](https://dev.mysql.com/doc/refman/8.4/en/innodb-parameters.html), [MariaDB redo log](https://mariadb.com/docs/server/server-usage/storage-engines/innodb/innodb-redo-log).

## Copies on Other Servers (Replication)

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "Main server writes\nto its binlog"
i: "Replica fetches it into\nits own relay log"
s: "Replica makes the\nsame changes"
p -> i
i -> s
```

Normally the main server **doesn't wait** for the replicas. If it fails, the last changes may be missing on them.

**Semi-synchronous** replication makes it wait until one replica has *received* the change. Two things to know:

- After **10 seconds** without an answer, it goes back to not waiting, by default. The app notices nothing. So monitor it.
- Received doesn't mean applied. The replica can still be behind when you read from it.

| | MySQL | MariaDB |
|---|---|---|
| Is the replica working? | `SHOW REPLICA STATUS\G` | The same |
| Is semi-sync on? | `SHOW STATUS LIKE 'Rpl_semi_sync_source_status';` | `SHOW STATUS LIKE 'Rpl_semi_sync_master_status';` |

**A replica isn't a backup.** If someone deletes a table, it's gone on the replica a moment later. See [Backup & Restore](../operations/backup-restore.md).

Sources: [MySQL](https://dev.mysql.com/doc/refman/8.4/en/replication-semisync.html), [MariaDB](https://mariadb.com/docs/server/ha-and-performance/standard-replication/semisynchronous-replication).

## Many Users at the Same Time

Someone who reads doesn't block someone who writes. The reader sees the old version from the undo log.

The catch: **a transaction that stays open for hours** forces the server to keep all old versions. The disk fills up and queries get slower. Look for it:

```sql
SELECT trx_id, trx_started, trx_mysql_thread_id
FROM information_schema.innodb_trx
ORDER BY trx_started;

SHOW ENGINE INNODB STATUS\G
```

In the long output, find **History list length**. If it keeps growing, an old transaction is usually the reason.

## Differences Between Versions

- **MySQL 8.0 has had no more normal updates since April 2026.** Move to 8.4 or 9.7: [Install & Upgrade](../operations/install-upgrade.md).
- **MariaDB 10.6** community support ended in July 2026.
- The **change buffer**, which delays some index writes, is off by default in MySQL 8.4. MariaDB removed it in 11.0.
- You can't simply put MariaDB on the files of a current MySQL, or the other way round. Export the data and import it.

Sources: [MySQL end of support](https://www.mysql.com/support/eol-notice.html), [MariaDB versions](https://mariadb.org/about/#maintenance-policy), [MariaDB change buffer](https://mariadb.com/docs/server/server-usage/storage-engines/innodb/innodb-change-buffering).

## See also

- [MySQL — Design Standards](design-standards.md)
- [MySQL — Common Issues](../troubleshooting/common-issues.md)
- [MySQL — Deploy](../deploy/index.md)
