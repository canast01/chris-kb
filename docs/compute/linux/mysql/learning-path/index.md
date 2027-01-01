---
tags:
  - learning-path
  - linux
description: "Learn MySQL step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# MySQL — Learning Path

<div class="kb-summary">
Learn MySQL step by step: what to read, what to try, and how to check that you understand it.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

Learn this picture first. Everything else fits into it:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "App"
m: "Memory:\nbuffer pool"
l: "Log: safe\nafter a crash"
f: "Data files"
b: "Binary log"
r: "Replica"
a -> m
m -> l: "at once"
m -> f: "later"
l -> b
b -> r
```

MySQL is free, so a small virtual machine is enough. Never practice on a real database.

## Step 1: how it works

**Read:** [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md), [Integrations](../architecture/integrations.md) and [Ports](../architecture/ports.md)

**Try:** make a table, stop the server hard, start it again, and look at your data

**You're ready when** you can explain why a replica can be behind.

## Step 2: build it

**Read:** [Deploy](../deploy/index.md) and [Install & Upgrade](../operations/install-upgrade.md)

**Try:** install 8.4 or 9.7 LTS, and connect from a second machine with TLS

**You're ready when** you know why the memory setting comes first.

## Step 3: run it every day

**Read:** [Health Checks](../operations/health-checks.md), [Procedures](../operations/procedures.md), [Backup & Restore](../operations/backup-restore.md), [CLI Reference](../operations/cli-reference.md) and [Scripts](../operations/scripts.md)

**Try:** make a backup, delete a table, and get it back to the minute before

**You're ready when** you have **restored** a backup, not only made one.

## Step 4: make it safe

**Read:** [Access Control](../security/access-control.md), [Authentication](../security/authentication.md), [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md)

**Try:** make an account that can only read one database, from one server

**You're ready when** no app signs in as `root`.

## Step 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md), [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation.md)

**Try:** open two sessions, block one with the other, and find the blocker

**You're ready when** you can name the slowest query of the day.

## What next

[PostgreSQL](../../postgresql/learning-path/index.md), to compare.
