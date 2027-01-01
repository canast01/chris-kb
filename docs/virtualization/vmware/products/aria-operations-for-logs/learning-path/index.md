---
description: "Aria Operations for Logs learning path: reading order through architecture, deployment, operations, security and troubleshooting pages."
tags:
  - aria-logs
  - learning-path
  - vmware

---
# Aria Operations for Logs — Learning Path

<div class="kb-summary">
Recommended reading order for VMware Aria Operations for Logs: architecture and sizing, deployment, daily operations, security and troubleshooting.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Reading Order

<!-- b1-aol -->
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
2. [Deploy](../deploy/index.md) and [Install and Upgrade](../operations/install-upgrade.md).
3. [Health Checks](../operations/health-checks.md), [Procedures](../operations/procedures.md) and
   [Backup and Restore](../operations/backup-restore.md).
4. [Security](../security/index.md).
5. [Troubleshooting](../troubleshooting/index.md).

Broadcom's full 8.18 guide (agents, searches, dashboards, content packs and administration) is a free
[PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf).

---

## See also

- [Aria for Logs — Deploy](../deploy/)
- [Aria for Logs — Procedures](../operations/procedures/)
- [Aria for Logs — Common Issues](../troubleshooting/common-issues/)
