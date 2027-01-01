---
description: "Aria Operations learning path: reading order through architecture, deployment, operations, security and troubleshooting pages."
tags:
  - aria-operations
  - learning-path
  - vmware

---
# Aria Operations — Learning Path

<div class="kb-summary">
Recommended reading order for VMware Aria Operations: architecture and design, deployment, daily operations (alerts, dashboards, capacity), upgrades and backup, security and troubleshooting.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Reading Order

<!-- b1-aop -->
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

1. [How It Works](../architecture/how-it-works.md) and [Design Standards](../architecture/design-standards.md).
2. [Deploy](../deploy/index.md).
3. [Alerts](../operations/alerts.md), [Dashboards](../operations/dashboards.md), [Capacity](../operations/capacity.md)
   and [Reports](../operations/reports.md).
4. [Health Checks](../operations/health-checks.md), [Install and Upgrade](../operations/install-upgrade.md) and
   [Backup and Restore](../operations/backup-restore.md).
5. [Security](../security/index.md) and [Troubleshooting](../troubleshooting/index.md).

Broadcom's full 8.18 guide is a free
[PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf).

---

## See also

- [Aria Operations — Deploy](../deploy/)
- [Aria Operations — Procedures](../operations/procedures/)
- [Aria Operations — Common Issues](../troubleshooting/common-issues/)
