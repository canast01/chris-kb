---
tags:
  - dell
  - learning-path
description: "Recommended reading order for Dell SRDF/A. Follow these stages in order to build a complete mental model before working with it in production."
---
# Dell SRDF/A (Asynchronous) — Learning Path

<div class="kb-summary">
Recommended reading order for Dell SRDF/A. Follow these stages in order to build a complete mental model before working with it in production.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

```d2
direction: right

S1: "Architecture" {shape: rectangle}
S2: "Deploy" {shape: rectangle}
S3: "Operations" {shape: rectangle}
S4: "Security" {shape: rectangle}
S5: "Troubleshoot" {shape: rectangle}

S1 -> S2
S2 -> S3
S3 -> S4
S4 -> S5
```

## Stage 1: Architecture

**Goal:** explain how SRDF/A copies data, and what its status can miss.

1. [How It Works](../architecture/how-it-works.md): cycles, consistency and DSE
2. [Design Standards](../architecture/design-standards.md): recovery and growth
3. [Ports](../architecture/ports.md) and [Integrations](../architecture/integrations.md): safe connections

**Check yourself:** what can `Consistent` miss?

---

## Stage 2: Deploy

**Goal:** set up pairs without erasing the wrong data.

1. [Deploy](../deploy/index.md): check every source and target
2. [Install and Upgrade](../operations/install-upgrade.md): check the whole path

**Check yourself:** what must you prove about R2 before its first copy?

---

## Stage 3: Operations

**Goal:** check replication and protect the right copy.

1. [Health Checks](../operations/health-checks.md): check every pair
2. [Procedures](../operations/procedures.md): learn the safety steps first
3. [Backup and Restore](../operations/backup-restore.md): protect R2 before a resync
4. [CLI Reference](../operations/cli-reference.md) and [Scripts](../operations/scripts.md): avoid false passes

**Check yourself:** why can failover leave R1 writable in a disaster?

---

## Stage 4: Security

**Goal:** limit who can change SRDF without losing emergency access.

1. [Access Control](../security/access-control.md) and [Authentication](../security/authentication.md)
2. [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md)

**Check yourself:** why isn't access to all of `symrdf` read-only?

---

## Stage 5: Troubleshoot

**Goal:** protect every copy while you find the problem.

1. [Common Issues](../troubleshooting/common-issues.md) and [Known Issues](../troubleshooting/known-issues.md)
2. [Diagnostics](../troubleshooting/diagnostics.md) and [Escalation](../troubleshooting/escalation.md)

**Check yourself:** the link works again. What must you check before you resume?

This path builds working knowledge. **It doesn't cover every exam topic.** Use Dell's
official exam guide and hands-on practice too.

---

## See also

- [Srdf A — Deploy](../deploy/)
- [Srdf A — Procedures](../operations/procedures/)
- [Srdf A — Common Issues](../troubleshooting/common-issues/)
