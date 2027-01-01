---
description: "Aria Suite Lifecycle design standards: 2 vCPU, 6 GB RAM, 78 GB thick disk, supported products and VMware Identity Manager 3.3, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-lcm
  - vmware

---
# Aria Suite Lifecycle — Design Standards

<div class="kb-summary">
Design standards for VMware Aria Suite Lifecycle 8.18 from Broadcom's documentation: appliance sizing, supported products, VMware Identity Manager 3.3 only, and using the interoperability matrix.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Appliance

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Size appliance"
n_b: "Check interop\nmatrix"
n_c: "Plan environments"
n_d: "vIDM 3.3\nin global env"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

| Item | Broadcom's minimum |
|---|---|
| vCPU | 2 |
| Memory | 6 GB |
| Storage | 78 GB, thick provisioned |
| vCenter and ESXi | 6.0 or later |

## Products It Manages

Aria Automation, Aria Automation Config, Aria Automation Orchestrator, Aria Operations, Aria Operations for Logs,
Aria Operations for Networks and VMware Identity Manager (Workspace ONE Access). Check versions in the VMware Product
Interoperability Matrix before installing or upgrading.

## Identity

Aria Suite Lifecycle uses the **VMware Identity Manager 3.3** clustered environment. It doesn't support Workspace ONE
Access 20.x or later.

---

## See also

- [Aria Suite Lifecycle — How It Works](../how-it-works/)
- [Aria Suite Lifecycle — Deploy](../../deploy/)
