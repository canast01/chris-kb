---
description: "How Aria Operations works: adapters, collector groups, analytics cluster, dynamic thresholds and policies, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-operations
  - vmware

---
# Aria Operations — How It Works

<div class="kb-summary">
How VMware Aria Operations works: adapters on cloud proxies or analytics nodes collect metrics and properties from endpoints, the analytics cluster stores them and calculates dynamic thresholds, and policies decide which alerts, symptoms and capacity settings apply to each object.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Data Flow

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Adapter instance\n(for example vCenter)"
n_c: "Cloud proxy or\ncollector group"
n_n: "Analytics nodes"
n_p: "Policies: alerts,\ncapacity, compliance"
n_u: "Dashboards, views,\nreports"
n_a -> n_c
n_c -> n_n
n_n -> n_p
n_p -> n_u
```

| Part | What it does |
|---|---|
| Primary node | First node; runs the cluster's management functions |
| Primary replica | Copy of the primary node when HA or continuous availability is on |
| Data nodes | Add capacity for more objects and adapters |
| Witness node | Tiebreaker between fault domains when continuous availability is on; it doesn't collect or store data |
| Cloud proxy | Collects data from endpoints, with one-way communication to the cluster |
| Collector group | Group of nodes of one type; if a node fails, its adapters move to another node in the group |

## Built-in Schedules

By default, dynamic threshold calculation runs at 2:00 am, predictive DRS at 6:00 pm and cost calculation at 9:00 am.
Broadcom advises backing up outside these times.

---

## See also

- [Aria Operations — Standards](../design-standards/)
- [Aria Operations — Deploy](../../deploy/)
- [Aria Operations Integrations](../integrations/)
