---
description: "Aria Operations design standards: sizing KB 2093783, node sizes, HA, continuous availability, cloud proxies and DR with Site Recovery Manager, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-operations
  - vmware

---
# Aria Operations — Design Standards

<div class="kb-summary">
Design standards for VMware Aria Operations 8.18 from Broadcom's guide: size with the Sizing Guidelines (KB 2093783), keep analytics nodes the same size, scale up before scaling out, use cloud proxies (not remote collectors), and understand that HA and continuous availability aren't disaster recovery.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Sizing

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Sizing Guidelines\nKB 2093783"
n_n: "Same-size\nanalytics nodes"
n_h: "HA or continuous\navailability"
n_d: "DR with Site\nRecovery Manager"
n_s -> n_n
n_n -> n_h
n_h -> n_d
```

- Use the **Sizing Guidelines (KB 2093783)** for node sizes and object counts; the guide doesn't list them.
- CPU: 2.0 GHz minimum, 2.4 GHz recommended. Keeping nodes within one socket helps performance.
- All analytics nodes in a cluster must be the same size. Scale nodes up before adding more.
- You can't grow a disk on a VM that has snapshots; remove them first.
- Remote collectors can't be newly deployed since 8.10 and must be replaced by cloud proxies before upgrading to 8.16
  or later (KB 83059).

## Availability

| Option | What it protects against | Notes |
|---|---|---|
| High availability | Loss of one analytics node | Doubles compute and capacity; use DRS anti-affinity rules |
| Continuous availability | Loss of a whole fault domain | Two fault domains plus a witness node; doubles compute and capacity |
| Disaster recovery | Loss of a site | Site Recovery Manager is the only supported tool |

Neither HA nor continuous availability is disaster recovery.

---

## See also

- [Aria Operations — How It Works](../how-it-works/)
- [Aria Operations — Deploy](../../deploy/)
