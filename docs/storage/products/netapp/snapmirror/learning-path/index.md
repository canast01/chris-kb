---
tags:
  - learning-path
  - netapp
description: "Learn NetApp SnapMirror step by step: what to read, what to try on a test system, and how to check that you understand it."
---
# NetApp SnapMirror — Learning Path

<div class="kb-summary">
Learn SnapMirror step by step: what to read, what to try, and how to check that you understand it.

*Applies to: SnapMirror*
</div>

Learn this picture first:

```d2
direction: right
a: "Source cluster" {
  v: "Volume: people work here"
}
b: "Destination cluster" {
  w: "Copy: read-only"
}
a.v -> b.w: "1. First copy: everything"
a.v -> b.w: "2. Later: only what changed"
b.w -> a.v: "3. After a failover: back again" {style.stroke-dash: 4}
```

You run most commands on the **destination**. After a failover, the direction turns around. **A resync in the wrong direction replaces the newest data**, so always ask first: which copy is right?

First learn the basics of [ONTAP](../../ontap/learning-path/index.md). Use two test clusters.

## Step 1: How it works

**Read:**

- [How It Works](../architecture/how-it-works.md) — types, policies, schedules and common snapshots
- [Design Standards](../architecture/design-standards.md) — how much data you may lose, and which setup fits
- [Policies and Layouts](../architecture/policies-and-topologies.md) — what is copied and kept, and more than one copy
- [Integrations](../architecture/integrations.md) — SnapCenter, active sync, cloud storage and the REST API

**You're ready when** you can explain lag, and why both sides must keep a common snapshot.

## Step 2: Set it up

**Read:** [Deploy](../deploy/index.md) and [Install & Upgrade](../operations/install-upgrade.md)

**Try:** connect two test clusters and copy one small volume

**You're ready when** a **scheduled** update has worked, not only one that you started.

## Step 3: Run it every day

**Read:**

- [Health Checks](../operations/health-checks.md) — state, errors and lag
- [Procedures](../operations/procedures.md) — failover, going back, and a safe failover test
- [Backup & Restore](../operations/backup-restore.md) — get one file or a full volume back
- [Storage VM Recovery](../operations/svm-dr.md) — a full SVM with its settings
- [Active Sync](../operations/active-sync.md) — two sites with automatic failover
- [Cloud and S3](../operations/object-storage.md) — copies in object storage
- [CLI Reference](../operations/cli-reference.md) — which cluster to use for each command
- [Scripts](../operations/scripts.md) — find late and missing copies

**Try:** test a failover with a clone. The real copy keeps running

**You're ready when** you can do the full test, there and back, on test volumes.

## Step 4: Make it safe

**Read:** [Access Control](../security/access-control.md), [Authentication](../security/authentication.md), [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md)

**You're ready when** you can show that the connection between the clusters is encrypted, and you know who may break a relationship.

## Step 5: Fix it

**Read:** [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md) and [Escalation](../troubleshooting/escalation.md)

**You're ready when** you know why "just resync it" is dangerous.

## What next

- [Exam Map](exam-map.md) — NetApp exam topics, and the page to read for each
- [SnapCenter — Learning Path](../../snapcenter/learning-path/index.md) — backups for databases
- [SnapMirror — Initial Configuration](../deploy/index.md)
