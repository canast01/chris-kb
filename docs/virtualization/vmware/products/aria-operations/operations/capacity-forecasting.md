---
description: "Aria Operations capacity forecasting: time remaining projections, demand and allocation models, buffers and What-If planning, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware

---
# Aria Operations — Capacity Forecasting

<div class="kb-summary">
Forecasting capacity with VMware Aria Operations 8.18: how time remaining is projected from usage history, choosing the demand or allocation model in policies, and using What-If analysis to plan new workloads and hardware.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. Forecasts need enough history to be useful; new installations show less accurate projections at first.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_h: "Usage history"
n_f: "Forecast"
n_t: "Time remaining"
n_p: "Policy: model,\nbuffers"
n_w: "What-If plans"
n_h -> n_f
n_f -> n_t
n_p -> n_t
n_t -> n_w
```

## How It Works

1. Aria Operations projects future use of CPU, memory and disk from collected history.
2. The policy sets whether the **demand** model (actual use) or **allocation** model (configured size and
   overcommit ratios) applies, and the capacity buffers to keep free.
3. **Time remaining** is when the projection crosses usable capacity.
4. **What-If analysis** adds planned VMs or hosts to see the effect before buying or deploying.

## Verify

- Policies use the model your organization plans with, and What-If plans exist for known projects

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
