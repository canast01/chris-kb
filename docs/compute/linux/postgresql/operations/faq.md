---
tags:
  - postgresql
  - faq
  - operations
description: "Short answers about PostgreSQL versions, memory, upgrades, replicas, connections, slow queries and backups."
---
# PostgreSQL — Frequently Asked Questions

<div class="kb-summary">
Short answers about versions, memory, upgrades, replicas and backups.

*Applies to: PostgreSQL 15 to 19 on RHEL and Ubuntu LTS*
</div>

```d2
direction: right
a: "Choose a supported version"
b: "Test your backups"
c: "Watch replicas and disk"
a -> b
b -> c
```

## General

**Q: Which version should I use for a new server?**
A: A version that's supported by both PostgreSQL and your app. In December 2026 that's 15 to 19. Version 18 has had more fixes than 19, which came out in November 2026. Version 14 is no longer supported. See [Version history](../release-notes.md).

**Q: How do I see which version is running?**
A: Run `SELECT version();` on the server. `psql --version` only shows the version of the client tool.

## Configuration

**Q: How much memory should I give it?**
A: The default `shared_buffers` is 128 MB. For a dedicated server with 1 GB of memory or more, PostgreSQL suggests starting at 25% of memory. Changing it needs a restart. Then measure before you change it again.

**Q: How do I turn on logical replication?**
A: Set `wal_level = logical` and restart. Create a publication on the source and a subscription on the target. It doesn't copy table changes such as new columns, so apply those yourself.

## Operations

**Q: Can I skip a major version when I upgrade?**
A: Yes. `pg_upgrade` goes from 9.2 or later straight to the current version. Read the release notes for each version you skip. See [Install and upgrade](install-upgrade.md).

**Q: How do I upgrade with very little downtime?**
A: Build a new server on the new version, copy the data with logical replication, then switch the apps. Practice it first.

**Q: How do I add a replica?**
A: Use `pg_basebackup` with `-R`. See [Add a replica](procedures.md#add-a-replica).

## Troubleshooting

**Q: What does "too many clients already" mean?**
A: Every connection is in use. Find the app that holds the most before you raise `max_connections`, which needs a restart and more memory. A connection pooler such as PgBouncer is often the better fix.

**Q: Queries got slow after a big data load. Why?**
A: The statistics may be old. Run `ANALYZE` on the tables you loaded. If it's still slow, look at the query with `EXPLAIN`. **`EXPLAIN ANALYZE` really runs the query**, so don't use it on a statement that changes data.

## Backup and Recovery

**Q: Is a replica a backup?**
A: No. A bad `DELETE` is copied to the replica too. You need backups as well.

**Q: How often should I back up?**
A: Ask the owner how much data they can afford to lose. Regular full backups plus WAL archiving let you go back to almost any moment.

**Q: Can I restore just one table?**
A: Yes, from a `pg_dump` file. From a full server backup, restore to another server, then copy the table with `pg_dump -t`.

## See also

- [PostgreSQL — Operations](index.md)
- [PostgreSQL — Troubleshooting](../troubleshooting/index.md)
