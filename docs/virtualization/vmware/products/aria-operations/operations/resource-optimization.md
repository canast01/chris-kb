---
description: "Aria Operations resource optimization: Workload Optimization, business intent, Reclaim, Rightsizing and Workload Placement, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware
---
# Aria Operations — Resource Optimization

<div class="kb-summary">
Optimizing resources with VMware Aria Operations 8.18: Workload Optimization to balance clusters by operational and business intent, Reclaim for wasted resources, Rightsizing for VM sizes, and Workload Placement for new VMs.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. The guide asks for DRS activated and fully automated on the clusters Workload Optimization manages.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Workload Optimization\n(balance, intent)"
n_b: "Reclaim"
n_c: "Rightsizing"
n_d: "Workload Placement"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Tools

| Tool | What it does |
|---|---|
| Workload Optimization | Balances or consolidates VMs across clusters in a data center, by operational intent and **business intent** (for example tags); run now or on a schedule |
| Reclaim | Lists idle and powered-off VMs, old snapshots and orphaned disks to remove |
| Rightsizing | Recommends CPU and memory changes for oversized and undersized VMs |
| Workload Placement | Suggests where new VMs fit |

## Verify

- Optimization results are reviewed before scheduling, and reclaimed resources show in capacity remaining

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
