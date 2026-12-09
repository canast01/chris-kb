---
description: "Aria Operations capacity: time remaining, capacity remaining, reclaim, rightsizing and What-If analysis, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware

---
# Aria Operations — Capacity

<div class="kb-summary">
Capacity management in VMware Aria Operations 8.18: time remaining and capacity remaining for clusters and data centers, reclaiming idle and oversized resources, rightsizing VMs and testing changes with What-If analysis.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. Capacity settings, such as the demand or allocation model and buffers, come from the policy for each object.

```mermaid
flowchart LR
    A["Assess: time and<br/>capacity remaining"] --> B["Reclaim idle<br/>resources"] --> C["Rightsize VMs"] --> D["What-If before<br/>changes"]
```

## Features

| Feature | Use |
|---|---|
| Time remaining | How long until a cluster or data center runs out of CPU, memory or disk, based on forecasts |
| Capacity remaining | How much more workload fits now |
| Reclaim | Finds powered-off and idle VMs, old snapshots and orphaned disks |
| Rightsizing | Finds oversized and undersized VMs |
| What-If analysis | Models adding or removing VMs or hosts before you change anything |

## Verify

- Each cluster's time remaining is above your planning threshold, or a purchase or reclaim plan exists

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
