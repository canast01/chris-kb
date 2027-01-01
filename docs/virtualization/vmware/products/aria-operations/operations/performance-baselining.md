---
description: "Aria Operations performance baselining: dynamic thresholds, Troubleshooting Workbench, trend views and comparisons, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware
---
# Aria Operations — Performance Baselining

<div class="kb-summary">
Using VMware Aria Operations 8.18 to establish performance baselines: let dynamic thresholds learn, compare metrics over time in the Troubleshooting Workbench and views, and save trend views for before-and-after checks.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Let thresholds\nlearn"
n_b: "Trend views"
n_c: "Compare before\nand after changes"
n_d: "Workbench for\ndeviations"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Approach

1. Collect for a while so dynamic thresholds reflect normal load.
2. Build **trend views** for the metrics that matter (CPU ready, memory, latency) and save them.
3. Before and after a change, compare the trend view for the same period length.
4. Use the **Troubleshooting Workbench** to find metrics outside their normal range on an object and its related
   objects.

## Verify

- Saved trend views exist for key clusters and applications, and deviations are explained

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
