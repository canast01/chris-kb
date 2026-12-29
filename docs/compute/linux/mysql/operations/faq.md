---
tags:
  - mysql
  - faq
  - operations
description: "Short answers about MySQL versions, memory, binary logs, upgrades, replicas, connections, slow queries and backups."
---
# MySQL — Frequently Asked Questions

<div class="kb-summary">
Short answers about versions, memory, upgrades, replicas and backups.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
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
A: A long-term (LTS) version that your app supports. In December 2026 those are 9.7 and 8.4. **Don't start on 8.0**, because its support ended in April 2026. See [Version history](../release-notes.md).

**Q: How do I see which version is running?**
A: Run `SELECT VERSION();` on the server. `mysql --version` only shows the version of the client tool.

**Q: Is MariaDB the same as MySQL?**
A: No. They started from the same code, but backups, replication and some commands are different now. Use MariaDB's own guides for MariaDB.

## Configuration

**Q: How much memory should I give it?**
A: The default `innodb_buffer_pool_size` is only 128 MB. On a server that only runs MySQL, people often use 50 to 75% of the memory. You can change it [without a restart](procedures.md#change-the-memory-size).

**Q: Do I need to turn on the binary log?**
A: No, it's on by default. Check with `SHOW VARIABLES LIKE 'log_bin';`. Replication and going back to a point in time both need it.

## Operations

**Q: Can I go from 8.0 straight to 9.7?**
A: No. Go to 8.4 first. See [Install and upgrade](install-upgrade.md).

**Q: How do I upgrade with very little downtime?**
A: Upgrade the replicas first, switch the apps to one of them, then upgrade the old source.

**Q: How do I add a replica?**
A: See [Add a replica](procedures.md#add-a-replica).

## Troubleshooting

**Q: What does "Too many connections" mean?**
A: Every connection is in use. The default limit is 151. Find the app that holds the most before you raise it, because each connection can use more memory.

**Q: Queries got slow. Where do I start?**
A: Look for blocked sessions, then for slow queries. See [Common issues](../troubleshooting/common-issues.md#queries-are-slow).

## Backup and Recovery

**Q: Is a replica a backup?**
A: No. A bad `DELETE` is copied to the replica too. You need backups as well.

**Q: How often should I back up?**
A: Ask the owner how much data they can afford to lose. Regular full backups, plus copies of the binary logs, let you go back to almost any moment.

**Q: Can I restore just one table?**
A: Yes. Restore to a test server first, then copy the table. See [Get back one table](backup-restore.md#get-back-one-table).

## See also

- [MySQL — Operations](index.md)
- [MySQL — Troubleshooting](../troubleshooting/index.md)
