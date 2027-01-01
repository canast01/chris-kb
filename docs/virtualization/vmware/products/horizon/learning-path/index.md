---
description: "Horizon 8 learning path: reading order through architecture, deployment, operations, security and troubleshooting pages."
tags:
  - horizon
  - learning-path
  - vmware

---
# Horizon — Learning Path

<div class="kb-summary">
Recommended reading order for Omnissa Horizon 8: architecture and limits, deployment, daily operations and backups, security and troubleshooting.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Reading Order

<!-- b1-hz -->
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
   [Ports](../architecture/ports.md).
2. [Deploy](../deploy/index.md).
3. [Health Checks](../operations/health-checks.md), [Backup and Restore](../operations/backup-restore.md),
   [Install and Upgrade](../operations/install-upgrade.md) and [CLI Reference](../operations/cli-reference.md).
4. [Security](../security/index.md).
5. [Troubleshooting](../troubleshooting/index.md).

Omnissa's guides are free at [docs.omnissa.com](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/)
and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide is on Tech Zone.

---

## See also

- [Horizon — Deploy](../deploy/)
- [Horizon — Procedures](../operations/procedures/)
- [Horizon — Common Issues](../troubleshooting/common-issues/)
