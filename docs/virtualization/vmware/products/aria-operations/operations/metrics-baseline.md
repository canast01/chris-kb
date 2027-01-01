---
description: "Aria Operations metrics baseline: dynamic thresholds, their daily calculation, symptoms and super metrics, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware

---
# Aria Operations — Metrics Baseline

<div class="kb-summary">
How VMware Aria Operations 8.18 learns normal behavior: dynamic thresholds calculated from each metric's history, used by symptoms and anomaly detection, plus super metrics for your own calculations.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. Dynamic thresholds are calculated by default at 2:00 am each day.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_h: "Metric history"
n_d: "Dynamic threshold\n(daily at 2:00 am)"
n_s: "Symptoms and\nanomalies"
n_m: "Super metrics"
n_h -> n_d
n_d -> n_s
n_m -> n_s
```

## Baselines

- **Dynamic thresholds** learn each metric's normal range from its history, so symptoms can fire on unusual values
  rather than fixed numbers.
- **Static thresholds** are still available in symptom definitions for hard limits.
- **Super metrics** combine metrics with formulas (for example an average across a cluster's VMs) and can be used in
  symptoms, views and dashboards. They're created under Configurations and activated in policies.

## Verify

- Key metrics have enough history for dynamic thresholds, and super metrics are active in the right policies

---

## See also

- [Alert Management](alert-management.md)
- [Aria Operations: Alert Definitions and Policies](alerts.md)
- [Aria Operations Backup & Restore](backup-restore.md)
- [Aria Operations — Operations](index.md)
- [Aria Operations — Architecture](../../architecture/)
- [Aria Operations — Deploy](../../deploy/)
- [Aria Operations — Security](../../security/)
- [Aria Operations — Troubleshooting](../../troubleshooting/)
