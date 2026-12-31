---
tags:
  - architecture
  - linux
  - postgresql
description: "Design PostgreSQL: choose high availability, connection limits, memory settings, disks and a backup method."
---
# PostgreSQL — Design Standards

<div class="kb-summary">
How to choose high availability, connections, memory, disks and backup for a new PostgreSQL server.

*Applies to: PostgreSQL 15 to 19 on Linux*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Who does\nthe failover?" {shape: diamond}
m: "Streaming\nreplication"
p: "Patroni with etcd\n(3 or more nodes)"
c: "Managed service"
q -> m: "a person"
q -> p: "software"
q -> c: "the cloud\nprovider"
```

## Before you begin

Agree on these with the application's owner first:

- How much data can you lose, and how long can it be down?
- How many connections does the app open at its busiest time?
- Which PostgreSQL versions does the app support? Choose one with [years of support left](https://www.postgresql.org/support/versioning/).

## High availability

| Choice | Failover | Know this first |
|---|---|---|
| Streaming replication | **By hand** | PostgreSQL itself never fails over on its own |
| Patroni | Automatic | Needs a separate, healthy cluster of etcd, Consul or ZooKeeper, or Kubernetes. Plan three or more nodes for it |

**Stop the old primary before you promote a standby.** If both accept changes, you get two different databases, and joining them again means losing one side's changes.

After a failover, apps must find the new primary. Plan this: a proxy, a virtual IP, or a connection string that lists all servers with `target_session_attrs=read-write`.

## Connections

- The default `max_connections` is 100. **Don't raise it to thousands.** Put PgBouncer in front instead.
- Add up all pools. With 10 app servers and a pool of 20 each, you need 200 connections.
- Keep a few connections free for admins (`superuser_reserved_connections`).

## Memory: where to start

| Setting | Default | Start with | Why |
|---|---|---|---|
| `shared_buffers` | 128 MB | 25% of memory on a dedicated server | PostgreSQL also uses the operating system's cache. Over 40% rarely helps |
| `effective_cache_size` | 4 GB | About 75% of memory | **Reserves nothing.** It only tells the planner what to expect |
| `work_mem` | 4 MB | Raise it slowly | **Each sort or hash can use this much, in every session.** One query can use it many times |
| `maintenance_work_mem` | 64 MB | More, for faster index builds and vacuum | Each autovacuum worker can use it too, unless `autovacuum_work_mem` is set |

Too much `work_mem` is a common reason why Linux kills PostgreSQL for lack of memory. Raise it for one report or role instead: `ALTER ROLE reporting SET work_mem = '64MB';`

These are starting points. Measure with your own work, then change one setting at a time.

## Disks

- Put the data on storage that **really** writes to disk when asked. Never turn `fsync` off on a server with data you need.
- A separate disk for `pg_wal` helps on busy systems. Watch its free space, because **PostgreSQL stops when it's full**.
- Turn on data checksums, so damage is found early. They're on by default for new clusters from version 18.

## Backup

| Method | What it gives you |
|---|---|
| `pg_basebackup` or pgBackRest, **plus a WAL archive** | Restore the whole server to any moment |
| `pg_dump` | One database, at one moment. Useful for moving data. **It can't be used with a WAL archive** |

- The WAL archive decides how much you can lose. A file is sent when it's full, or after `archive_timeout`.
- The archive command must **fail** if the copy failed, and must **never overwrite** a file. A tool like pgBackRest does this for you.
- Keep a copy away from the server, and **test a restore** on a schedule.

## Verify

```sql
SELECT name, setting, unit, source FROM pg_settings
WHERE name IN ('max_connections','shared_buffers','effective_cache_size','work_mem',
               'maintenance_work_mem','fsync','data_checksums','archive_mode');

-- failed_count must not grow, and last_archived_time must be recent
SELECT archived_count, last_archived_time, failed_count, last_failed_time FROM pg_stat_archiver;
```

Then **test a failover and a restore** before production. Nothing here was run on a production server.

Sources: [memory settings](https://www.postgresql.org/docs/current/runtime-config-resource.html),
[high availability](https://www.postgresql.org/docs/current/high-availability.html),
[backup and WAL archive](https://www.postgresql.org/docs/current/continuous-archiving.html),
[checksums](https://www.postgresql.org/docs/current/checksums.html),
[Patroni](https://patroni.readthedocs.io/en/latest/)

---

## See also

- [PostgreSQL — How It Works](how-it-works.md)
- [PostgreSQL — Integrations](integrations.md)
- [PostgreSQL — Backup and Restore](../operations/backup-restore.md)
