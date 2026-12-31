---
tags:
  - learning-path
  - windows
  - sql-server
description: "Learn SQL Server administration in five stages: how it works, build one, run it, secure it and fix it."
---
# SQL Server — Learning Path

<div class="kb-summary">
The order to read the SQL Server pages in, and what you should be able to do after each stage.

*Applies to: SQL Server 2019 / 2022 / 2025 on Windows Server*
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

**Use a test server.** Developer edition is free for this. Don't practice on a production server.

## Stage 1: how it works

**Read:** [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md), [Integrations](../architecture/integrations.md), [Ports](../architecture/ports.md)

**Remember:**

- SQL Server writes a change to the **log** before the data file.
- In the full recovery model, only a **log backup** lets SQL Server use the log space again. The file itself doesn't get smaller.
- With a synchronous replica, a slow network makes every commit slower.
- `max server memory` has no useful limit by default. Always set it.

**You're ready when** you can explain why a log file grows, and what stops it.

## Stage 2: build one

**Read:** [Deploy](../deploy/index.md), [Install and Upgrade](../operations/install-upgrade.md)

**Remember:**

- Use a group managed service account (gMSA) if you can. Windows changes its password for you.
- Give all tempdb data files the same size **and the same growth**. Don't turn growth off.
- Setup suggests a value for `MAXDOP`. For a server with one NUMA node, Microsoft's limit is the number of logical processors, and **not more than 8**.
- Update the **secondary** replicas first, then fail over, then update the old primary.

**You're ready when** you have installed an instance and checked its memory and tempdb settings.

## Stage 3: run it

**Read:** [Health Checks](../operations/health-checks.md), [Backup and Restore](../operations/backup-restore.md), [Procedures](../operations/procedures.md), [CLI Reference](../operations/cli-reference.md), [Scripts](../operations/scripts.md)

**Remember:**

- How often you back up the log decides **how much data you can lose**. Agree on it with the data's owner.
- `RESTORE VERIFYONLY` doesn't check the data inside the backup. **Only a real restore proves it.**
- Use `COPY_ONLY` for an extra full backup, so your differential backups still work.
- Check databases for damage often enough that you still have a good backup.

**You're ready when** you have restored a database to an exact time on another server.

## Stage 4: secure it

**Read:** [Authentication](../security/authentication.md), [Access Control](../security/access-control.md), [Encryption](../security/encryption.md), [Hardening](../security/hardening.md)

**Remember:**

- Prefer Windows logins. Disable `sa`, and keep `sysadmin` small.
- **If you encrypt a database, back up its certificate and private key, and store them somewhere else.** Without them you can't restore the database.
- Use SQL Server Audit. Microsoft plans to remove the old C2 audit mode.

**You're ready when** you can list who has `sysadmin`, and have restored an encrypted database on another server.

## Stage 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md), [Known Issues](../troubleshooting/known-issues.md), [Escalation](../troubleshooting/escalation.md)

**Remember:**

- Read the error log first. It has more detail than the message the user sees.
- For slow queries, look for **blocking** before you change anything. Query Store shows when a plan changed.
- With damaged data, **restore**. Repair can delete data.

**You're ready when** you can find the first blocker in a chain, and explain a failed login from the error log.

## See also

- [Windows Server — Learning Path](../../learning-path/index.md)
- [SQL Server — Release Notes](../release-notes.md)

Sources: [the transaction log](https://learn.microsoft.com/en-us/sql/relational-databases/logs/the-transaction-log-sql-server),
[memory](https://learn.microsoft.com/en-us/sql/database-engine/configure-windows/server-memory-server-configuration-options),
[MAXDOP](https://learn.microsoft.com/en-us/sql/database-engine/configure-windows/configure-the-max-degree-of-parallelism-server-configuration-option),
[updating an availability group](https://learn.microsoft.com/en-us/sql/database-engine/availability-groups/windows/upgrading-always-on-availability-group-replica-instances),
[VERIFYONLY](https://learn.microsoft.com/en-us/sql/t-sql/statements/restore-statements-verifyonly-transact-sql),
[copy-only backups](https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/copy-only-backups-sql-server),
[encrypted databases](https://learn.microsoft.com/en-us/sql/relational-databases/security/encryption/transparent-data-encryption),
[C2 audit](https://learn.microsoft.com/en-us/sql/database-engine/configure-windows/c2-audit-mode-server-configuration-option)
