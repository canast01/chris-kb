---
tags:
  - dell
  - learning-path
description: "Recommended reading order for Dell SRDF/S. Follow these stages in order to build a complete mental model before working with it in production."
---
# Dell SRDF/S (Synchronous) — Learning Path

<div class="kb-summary">
Recommended reading order for Dell SRDF/S. Follow these stages in order to build a complete mental model before working with it in production.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: down

s1: "Learn how writes and links work" {shape: rectangle}
s2: "Deploy without erasing data" {shape: rectangle}
s3: "Check and protect every copy" {shape: rectangle}
s4: "Limit who can make changes" {shape: rectangle}
s5: "Troubleshoot safely" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Stage 1: Architecture

**Goal:** explain how SRDF/S protects writes, and what can happen when a link fails.

1. [How It Works](../architecture/how-it-works.md): states, consistency and link settings
2. [Design Standards](../architecture/design-standards.md): delays and failure choices
3. [Ports](../architecture/ports.md) and [Integrations](../architecture/integrations.md): safe connections, and how Metro is different

**Check yourself:** why can domino mode stop an app?

---

## Stage 2: Deploy

**Goal:** set up pairs without erasing the wrong data.

1. [Deploy](../deploy/index.md): prove that R2 has no data you need
2. [Install and Upgrade](../operations/install-upgrade.md): check the whole path

**Check yourself:** why isn't adaptive copy full protection?

---

## Stage 3: Operations

**Goal:** check every pair and protect the right copy.

1. [SRDF safety steps](../../srdf-a/operations/procedures.md#before-any-srdf-change): learn these first
2. [Health Checks](../operations/health-checks.md): check modes and states separately
3. [Procedures](../operations/procedures.md) and [Backup and Restore](../operations/backup-restore.md): plan repairs and recovery
4. [CLI Reference](../operations/cli-reference.md) and [Scripts](../operations/scripts.md): avoid false passes

**Check yourself:** what must you check before someone repairs a failed link?

---

## Stage 4: Security

**Goal:** limit risky changes without losing emergency access.

1. [Access Control](../security/access-control.md) and [Authentication](../security/authentication.md)
2. [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md)

**Check yourself:** why isn't `ready r1` a read-only check?

---

## Stage 5: Troubleshoot

**Goal:** protect every copy while you find the problem.

1. [Common Issues](../troubleshooting/common-issues.md) and [Known Issues](../troubleshooting/known-issues.md)
2. [Diagnostics](../troubleshooting/diagnostics.md) and [Escalation](../troubleshooting/escalation.md)

**Check yourself:** why doesn't `Partitioned` show which copy is right?

This path builds working knowledge. **It doesn't cover every exam topic.** Use Dell's
official exam guide and hands-on practice too.

---

## See also

- [Srdf S — Deploy](../deploy/)
- [Srdf S — Procedures](../operations/procedures/)
- [Srdf S — Common Issues](../troubleshooting/common-issues/)
