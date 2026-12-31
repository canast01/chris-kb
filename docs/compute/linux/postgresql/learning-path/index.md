---
tags:
  - learning-path
  - linux
  - postgresql
description: "Learn PostgreSQL administration in five stages: how it works, build one, run it, secure it and fix it."
---
# PostgreSQL — Learning Path

<div class="kb-summary">
The order to read the PostgreSQL pages in, and what you should be able to do after each stage.

*Applies to: PostgreSQL 15 to 19 on Linux*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "1. How it works"
b: "2. Build one"
c: "3. Run it"
d: "4. Secure it"
e: "5. Fix it"
a -> b -> c -> d -> e
```

**Use a test server.** PostgreSQL is free, so a small virtual machine is enough. Don't practice on a production server.

## Stage 1: how it works

**Read:** [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md), [Integrations](../architecture/integrations.md), [Ports](../architecture/ports.md)

**Remember:**

- A change goes to the **write-ahead log** before the data files.
- An `UPDATE` leaves an old row version behind. Vacuum cleans it up.
- Streaming replication is **asynchronous** unless you set `synchronous_standby_names`.
- A replication slot that nobody reads can fill the disk.

**You're ready when** you can explain why a table grows although its number of rows stays the same.

## Stage 2: build one

**Read:** [Deploy](../deploy/index.md), [Install and Upgrade](../operations/install-upgrade.md)

**Remember:**

- Choose a version with years of support left. **Version 14 is out of support.**
- Turning on `archive_mode` needs a restart, so do it at the start.
- A **minor** update (17.4 to 17.5) keeps the data files. A **major** upgrade (16 to 17) needs `pg_upgrade`, a dump and restore, or logical replication.

**You're ready when** you have a primary and a standby, and you can see the standby in `pg_stat_replication`.

## Stage 3: run it

**Read:** [Health Checks](../operations/health-checks.md), [Backup and Restore](../operations/backup-restore.md), [Procedures](../operations/procedures.md), [CLI Reference](../operations/cli-reference.md), [Scripts](../operations/scripts.md)

**Remember:**

- To go back to a point in time you need a base backup **and** the WAL archive. `pg_dump` can't do it.
- Look for transactions that stay open for hours. They stop the cleanup of old rows.
- **Only a real restore proves a backup.**

**You're ready when** you have restored a server to an exact time on another machine.

## Stage 4: secure it

**Read:** [Authentication](../security/authentication.md), [Access Control](../security/access-control.md), [Encryption](../security/encryption.md), [Hardening](../security/hardening.md)

**Remember:**

- In `pg_hba.conf`, **the first line that matches decides**. Later lines aren't read.
- Use `scram-sha-256`. MD5 is deprecated.
- Apps never connect as `postgres`.
- For audit logs, the extension is called `pgaudit`, without an underscore.

**You're ready when** you can read a `pg_hba.conf` and say who can connect from where.

## Stage 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md), [Known Issues](../troubleshooting/known-issues.md), [Escalation](../troubleshooting/escalation.md)

**Remember:**

- **Never delete files in `pg_wal` by hand.**
- `EXPLAIN ANALYZE` **runs** the query. For an `UPDATE` or `DELETE`, put it between `BEGIN` and `ROLLBACK`.
- Find who blocks whom with `pg_blocking_pids()`. Use `pg_cancel_backend()` before `pg_terminate_backend()`, and never `kill -9`.

**You're ready when** you can find the session that blocks others, and explain a slow query from its plan.

## See also

- [Linux — Learning Path](../../learning-path/index.md)
- [PostgreSQL — Release Notes](../release-notes.md)

Sources: [supported versions](https://www.postgresql.org/support/versioning/),
[upgrading](https://www.postgresql.org/docs/current/upgrading.html),
[WAL archive](https://www.postgresql.org/docs/current/continuous-archiving.html),
[pg_hba.conf](https://www.postgresql.org/docs/current/auth-pg-hba-conf.html),
[passwords](https://www.postgresql.org/docs/current/auth-password.html),
[EXPLAIN](https://www.postgresql.org/docs/current/sql-explain.html),
[pgaudit](https://github.com/pgaudit/pgaudit)
