---
description: "Aria Operations operations: alerts, dashboards, capacity, optimization, reports, health, upgrades and backup, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware

---
# Aria Operations — Operations

<div class="kb-summary">
Running VMware Aria Operations day to day: alerts, dashboards, capacity and optimization, reports, cluster health, upgrades and backups, with links to each page.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. Product tasks are in the main UI; cluster tasks are in the admin interface at `https://<primary-node>/admin`.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Alerts"
n_b: "Dashboards"
n_c: "Capacity and\noptimization"
n_d: "Reports"
n_e: "Cluster health"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Pages

- Monitoring: [Alerts](alerts.md), [Alert Management](alert-management.md), [Dashboards](dashboards.md),
  [Dashboard Standards](dashboard-standards.md), [Health Monitoring](health-monitoring.md)
- Capacity: [Capacity](capacity.md), [Capacity Forecasting](capacity-forecasting.md),
  [Resource Optimization](resource-optimization.md), [Metrics Baseline](metrics-baseline.md),
  [Performance Baselining](performance-baselining.md), [Reports](reports.md)
- Platform: [Health Checks](health-checks.md), [Procedures](procedures.md), [Backup and Restore](backup-restore.md),
  [Install and Upgrade](install-upgrade.md), [CLI Reference](cli-reference.md), [Scripts](scripts.md), [FAQ](faq.md)
