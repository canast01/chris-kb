---
tags:
  - dell
  - learning-path
description: "Dell VPLEX learning path: architecture, deployment, operations, security and troubleshooting pages in order, based on Dell's GeoSynchrony 6.2 SP2 CLI guide and release notes."
---
# Dell VPLEX — Learning Path

<div class="kb-summary">
Recommended reading order for Dell VPLEX, from how it works to troubleshooting. The pages use Dell's GeoSynchrony 6.2 SP2 CLI guide and release notes; read them in order before working on a production system.

*Applies to: VPLEX*
</div>

## Before you begin

The pages below were rewritten from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00,
April 2026) and the **6.2 SP2 P1 release notes**. Practise on a lab system, not production.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s1: "1. Architecture"
n_s2: "2. Deployment"
n_s3: "3. Operations"
n_s4: "4. Security"
n_s5: "5. Troubleshooting"
n_s1 -> n_s2
n_s2 -> n_s3
n_s3 -> n_s4
n_s4 -> n_s5
```

## Stage 1 — Architecture

**Goal:** understand how VPLEX turns back-end LUNs into virtual volumes, and how a Metro behaves when the clusters
lose contact.

- [How It Works](../architecture/how-it-works.md) — Local and Metro, the object hierarchy, write-through cache,
  detach rules and Cluster Witness
- [Design Standards](../architecture/design-standards.md) — naming, storage views, zoning and Metro requirements
- [Integrations](../architecture/integrations.md) — back-end arrays, hosts and vSphere, RecoverPoint, notifications
- [Ports](../architecture/ports.md) — what's confirmed and what to check in the Security Configuration Guide

**Why first:** in a Metro, choosing the wrong winning cluster after a link outage discards the other cluster's
writes. You need the model before you touch the system.

## Stage 2 — Deployment

- [Deploy](../deploy/index.md) — EZ-Setup, claiming storage, building volumes and storage views
- [Install and Upgrade](../operations/install-upgrade.md) — supported versions and non-disruptive upgrades

## Stage 3 — Operations

- [CLI Reference](../operations/cli-reference.md) — logging in, the context tree and the main commands
- [Health Checks](../operations/health-checks.md) — the daily routine
- [Procedures](../operations/procedures.md) — consistency groups, link-outage recovery, provisioning and migration
- [Backup and Restore](../operations/backup-restore.md) — meta-volume backups and recovery checks
- [Scripts](../operations/scripts.md) — repeatable checks with `source` and `capture`

## Stage 4 — Security

- [Authentication](../security/authentication.md) — accounts, directory services and password policy
- [Access Control](../security/access-control.md) — users, shell limits and storage views
- [Encryption](../security/encryption.md) — data at rest on the arrays, certificates and the inter-cluster VPN
- [Hardening](../security/hardening.md) — a checklist

## Stage 5 — Troubleshooting

- [Common Issues](../troubleshooting/common-issues.md) — symptoms and first checks
- [Diagnostics](../troubleshooting/diagnostics.md) — read-only investigation, step by step
- [Known Issues](../troubleshooting/known-issues.md) — from Dell's release notes
- [Escalation](../troubleshooting/escalation.md) — working with Dell Support

---

## See also

- [Vplex — Deploy](../deploy/)
- [Vplex — Procedures](../operations/procedures/)
- [Vplex — Common Issues](../troubleshooting/common-issues/)
