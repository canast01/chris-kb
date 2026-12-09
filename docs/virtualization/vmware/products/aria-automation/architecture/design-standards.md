---
description: "Aria Automation design standards: appliance sizes, small and large deployments, load balancers, network ranges and scale limits, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-automation
  - vmware

---
# Aria Automation — Design Standards

<div class="kb-summary">
Design standards for VMware Aria Automation 8.18 from Broadcom's reference architecture: medium or extra-large appliance profiles, small (single node) or large (three nodes with load balancers) deployments, layer 2 adjacency and reserved internal network ranges.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Sizing

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    S["Small: 1 Lifecycle,<br/>1 vIDM, 1 Automation"] --> L["Large: 1 Lifecycle,<br/>3 vIDM, 3 Automation,<br/>2 load balancer VIPs"]
```

| Component | vCPU | Memory (GB) | Storage (GB) |
|---|---|---|---|
| Aria Automation, medium profile | 12 | 54 | 246 |
| Aria Automation, extra-large profile | 24 | 96 | 246 |
| VMware Identity Manager | 8 | 16 | 100 |
| Aria Suite Lifecycle | 2 | 6 | 78 |

## Deployments

- **Small**: one appliance each of Lifecycle, VMware Identity Manager and Aria Automation; no load balancers.
- **Large (clustered)**: three VMware Identity Manager and three Aria Automation appliances, each trio behind a load
  balancer VIP.

## Network

- All Aria Automation components must be layer 2 adjacent.
- Don't use addresses in `10.244.0.0/22` and `10.244.4.0/22`; they're reserved for internal service traffic
  (`vracli network k8s-subnets` can change them).
- The guide's scale tables list limits per profile, for example 20 tenants (medium) or 50 (extra large).

---

## See also

- [Aria Automation — How It Works](../how-it-works/)
- [Aria Automation — Deploy](../../deploy/)
