---
tags:
  - dell
  - learning-path
description: "Dell PowerScale learning path: reading order through architecture, deployment, operations, security and troubleshooting pages."
---
# Dell PowerScale (Isilon) — Learning Path

<div class="kb-summary">
Recommended reading order for Dell PowerScale (OneFS 9.10 and 9.13): architecture, deployment, operations, security and troubleshooting, with what each page covers.

*Applies to: PowerScale (Isilon) 9.x*
</div>

## Stage 1: Architecture

<!-- b1-ps -->
```mermaid
flowchart LR
    S1["Architecture"] --> S2["Deploy"] --> S3["Operations"] --> S4["Security"] --> S5["Troubleshoot"]
```

- [How It Works](../architecture/how-it-works.md): nodes, `/ifs`, suggested protection, SmartConnect, access zones and data services.
- [Design Standards](../architecture/design-standards.md): node minimums, protection, naming and a build checklist.
- [Integrations](../architecture/integrations.md) and [Ports](../architecture/ports.md).

## Stage 2: Deployment

- [Deploy](../deploy/index.md): planning, adding nodes, SmartConnect pools and first SyncIQ policy.
- [Install and Upgrade](../operations/install-upgrade.md): assessing, running, committing or rolling back an upgrade.

## Stage 3: Operations

- [Health Checks](../operations/health-checks.md): the read-only routine.
- [CLI Reference](../operations/cli-reference.md): common `isi` commands.
- [Procedures](../operations/procedures.md): safety steps, exports, shares, quotas, snapshot restores and SyncIQ failover and failback.
- [Backup and Restore](../operations/backup-restore.md): SnapshotIQ, SyncIQ, NDMP and configuration export.

## Stage 4: Security

- [Authentication](../security/authentication.md), [Access Control](../security/access-control.md),
  [Encryption](../security/encryption.md) and [Hardening](../security/hardening.md).

## Stage 5: Troubleshooting

- [Common Issues](../troubleshooting/common-issues.md), [Diagnostics](../troubleshooting/diagnostics.md),
  [Known Issues](../troubleshooting/known-issues.md) and [Escalation](../troubleshooting/escalation.md).

---

## See also

- [Powerscale — Deploy](../deploy/)
- [Powerscale — Procedures](../operations/procedures/)
- [Powerscale — Common Issues](../troubleshooting/common-issues/)
