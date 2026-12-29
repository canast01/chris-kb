---
tags:
  - learning-path
  - netapp
description: "Learn NetApp SnapCenter step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# NetApp SnapCenter — Learning Path

<div class="kb-summary">
Learn SnapCenter step by step: what to read, what to try, and how to check that you understand it.

*Applies to: NetApp SnapCenter 6.2*
</div>

Learn this picture first. It shows what happens in one backup:

```d2
direction: down
s: "1. SnapCenter Server starts the job"
p: "2. Plug-in: pause the database briefly"
o: "3. ONTAP makes a snapshot"
r: "4. Plug-in: the database runs normally again"
m: "5. SnapMirror copies the snapshot to a second system"
s -> p -> o -> r -> m
```

Step 5 is optional, but **without it, the backup stays on the same storage as the data**.

First learn the basics of [ONTAP](../../ontap/learning-path/index.md). Use a test server and a test database.

## Step 1: How it works

**Read:**

- [How It Works](../architecture/how-it-works.md) — the server, the plug-ins, its database and high availability
- [Design Standards](../architecture/design-standards.md) — names, checks and a setup list
- [Integrations](../architecture/integrations.md) — ONTAP, VMware, SQL Server, Oracle and the REST API

**You're ready when** you can explain the five steps above, and what a policy and a resource group are.

## Step 2: Set it up

**Read:** [Deploy](../deploy/index.md) and [Install & Upgrade](../operations/install-upgrade.md)

**Try:** add a test server and make your first backup

**You're ready when** your first backup **and a restore** have worked.

## Step 3: Run it every day

**Read:**

- [Health Checks](../operations/health-checks.md) — jobs, hosts and second copies
- [Procedures](../operations/procedures.md) — changes, clones and deleting backups
- [Backup & Restore](../operations/backup-restore.md) — SQL Server, Oracle and Windows
- [CLI Reference](../operations/cli-reference.md) — PowerShell commands and their risks
- [Scripts](../operations/scripts.md) — find failed and missing jobs

**Try:** restore a test database, then make a clone of it and delete the clone

**You're ready when** you can find a backup that **didn't run**, not only one that failed.

## Step 4: Make it safe

**Read:** [Access Control](../security/access-control.md), [Authentication](../security/authentication.md), [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md)

**You're ready when** each team sees only its own backups, and you know how to get SnapCenter itself back.

## Step 5: Fix it

**Read:** [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md) and [Escalation](../troubleshooting/escalation.md)

**Try:** stop the plug-in service on the test server. Find the fault from the job's log

**You're ready when** you can say which of the five steps failed.

## What next

- [SnapMirror — Learning Path](../../snapmirror/learning-path/index.md) — the second copy
- [SnapCenter — Deploy](../deploy/index.md)
