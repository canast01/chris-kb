---
tags:
  - azure
  - cost
description: "Azure cost: the seven steps that save most, in the right order, who should look at it each month, and hidden costs that surprise people."
---
# Azure Cost

<div class="kb-summary">
In Azure, you pay for what exists, not only for what you use. The largest savings come from switching off, making smaller, and only then from discounts.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

a: "1. See\nwho spends what"
b: "2. Warn\nbudget, anomaly"
c: "3. Switch off\nwhat's not needed"
d: "4. Make smaller"
e: "5. Discounts\nfor the rest"

a -> b -> c -> d -> e
```

## The seven steps

| # | Step | Typical saving |
|---|---|---|
| 1 | Test servers off at night and on weekends | About 65 % of their computing costs |
| 2 | Delete disks, addresses and gateways that nobody uses | Small, but forever |
| 3 | Smaller sizes for servers that are bored: [Advisor](advisor-recommendations/index.md) | Half for each step down |
| 4 | Use Windows and SQL licenses you already have (*Hybrid Benefit*) | The license part |
| 5 | Move old data to cooler storage: [Lifecycle](../storage/lifecycle-management/index.md) | Depends on the amount |
| 6 | Fewer logs: [Log Analytics](../monitoring/log-analytics/index.md#what-fills-it) | Often a surprise |
| 7 | [Reservation](reservations/index.md) or [savings plan](savings-plans/index.md) for what always runs | Up to 72 % of computing |

**Keep the order.** If you buy a reservation first, you pay for three years for servers that are too large.

## Surprises on the bill

| What | Why |
|---|---|
| VM is "stopped" and still costs | It was shut down **inside** Windows. Only *deallocated* costs no computing |
| VM is deleted, disk still costs | Disks stay |
| Traffic | Out to the internet, between regions, and through peering in both directions |
| Firewall, VPN gateway, Bastion | Cost for each hour, also without traffic |
| Snapshots and backups | Grow every month |
| Defender for Cloud, logs | For each server or GB |

## Every month, 30 minutes

1. What's more expensive than last month? [Cost Management](cost-management/index.md)
2. Did a [budget](budgets/index.md) or an [anomaly](cost-alerts/index.md) warn?
3. The first ten points in [Advisor](advisor-recommendations/index.md).
4. Are the reservations used by at least 95 %?
5. Costs without a tag: [who pays?](cost-allocation-tags/index.md)

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="advisor-recommendations/">
  <strong>Advisor Recommendations</strong>
  <span>Right-sizing, reserved instance, and idle resource recommendations from Azure Advisor.</span>
</a>

<a class="kb-card" href="budgets/">
  <strong>Budgets</strong>
  <span>Spending thresholds with email or action group alerts when costs approach or exceed budget.</span>
</a>

<a class="kb-card" href="cost-alerts/">
  <strong>Cost Alerts</strong>
  <span>Anomaly detection and budget breach alerts for subscriptions, resource groups, or services.</span>
</a>

<a class="kb-card" href="cost-allocation-tags/">
  <strong>Cost Allocation Tags</strong>
  <span>Tagging strategy to split and attribute costs by team, environment, or application.</span>
</a>

<a class="kb-card" href="cost-management/">
  <strong>Cost Management</strong>
  <span>Usage analysis, cost breakdowns by service, and trend reports across subscriptions.</span>
</a>

<a class="kb-card" href="cost-management-billing/">
  <strong>Cost Management Billing</strong>
  <span>Invoice review, payment methods, subscription billing details, and EA enrollment management.</span>
</a>

<a class="kb-card" href="reservations/">
  <strong>Reservations</strong>
  <span>1- or 3-year compute reservations for VMs, SQL, and other services to reduce costs up to 72%.</span>
</a>

<a class="kb-card" href="savings-plans/">
  <strong>Savings Plans</strong>
  <span>Flexible hourly spend commitments for compute (VMs, AKS, App Service).</span>
</a>
</div>

## Sources

- [Cost Management](https://learn.microsoft.com/azure/cost-management-billing/costs/overview-cost-management)
- [Optimize costs](https://learn.microsoft.com/azure/well-architected/cost-optimization/checklist)

## See also

- [Azure Governance](../governance/index.md)
- [Azure VM Sizes and Compute](../compute/index.md)
