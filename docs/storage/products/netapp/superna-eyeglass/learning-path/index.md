---
description: "Superna Eyeglass learning path: reading order through architecture, deployment, operations, security and troubleshooting pages."
tags:
  - learning-path
  - dell
---
# Superna Eyeglass — Learning Path

<div class="kb-summary">
Recommended reading order for Superna Eyeglass Disaster Recovery Edition: architecture, deployment, readiness and failover operations, security and troubleshooting.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Reading Order

<!-- b1-sup -->
```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Architecture"
n_d: "Deploy"
n_o: "Operations"
n_s: "Security"
n_t: "Troubleshoot"
n_a -> n_d
n_d -> n_o
n_o -> n_s
n_s -> n_t
```

1. [How It Works](../architecture/how-it-works.md), [Design Standards](../architecture/design-standards.md) and
   [Ports](../architecture/ports.md). You'll need to know PowerScale SyncIQ, SmartConnect and access zones.
2. [Deploy](../deploy/index.md) and [Install and Upgrade](../operations/install-upgrade.md).
3. [Health Checks](../operations/health-checks.md), [Procedures](../operations/procedures.md) and
   [Backup and Restore](../operations/backup-restore.md).
4. [Security](../security/index.md).
5. [Troubleshooting](../troubleshooting/index.md) and [Escalation](../troubleshooting/escalation.md).

Superna doesn't publish a certification exam that we could find. Dell's PowerScale exams cover SyncIQ itself.

---

## See also

- [Superna Eyeglass — Deploy](../../deploy/)
