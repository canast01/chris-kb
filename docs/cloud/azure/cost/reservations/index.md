---
tags:
  - azure
  - cost
description: "Azure reservations: find the right number, scope and flexibility, buy step by step, check the use, exchange and return, and the difference to capacity."
---
# Reservations

<div class="kb-summary">
With a reservation, you promise to use a certain size in a certain region for one or three years, and pay much less.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

a: "What always runs?"
s: "Buy 70 to 80%"
c: "Check use\neach month"
m: "Buy more,\nor exchange"

a -> s -> c -> m
```

## Reservation or savings plan?

| | Reservation | [Savings plan](../savings-plans/index.md) |
|---|---|---|
| Discount | Up to 72 % | Usually less |
| Fixed | Size family and region | Only an amount per hour |
| Exchange | From February 2027 no longer for most computing | **Not possible** |
| Return | Possible up to a limit | **Not possible** |
| For | Servers that stay the same for years; also SQL, storage, Cosmos DB | Changing sizes and regions |

Many use both: reservations for the solid base, a savings plan for what's above. Azure uses the reservation first.

## How many?

1. First switch off and make smaller: [Advisor](../advisor-recommendations/index.md).
2. **Reservations** → **Add** → the service → **Recommended**. Azure looks at the last 7, 30 or 60 days. Choose 60.
3. Buy at first only 70 to 80 % of what's recommended. Buying more later is always possible.
4. Ask: will this application still be here in three years, on this size?

A reservation doesn't belong to a certain VM. Azure looks each hour for a matching one. **Unused hours are lost** and don't carry over.

## Settings when you buy

| Setting | Advice |
|---|---|
| Scope | **Shared** or management group: finds more matching VMs |
| Instance size flexibility | On. One D4s then also counts for two D2s of the same series |
| Term | 1 year if you aren't sure |
| Payment | Monthly costs the same as at once |
| Renew automatically | Decide on purpose, and put the end in the calendar |

It covers **computing only**. Windows license, disks, network and backup are extra. Together with *Hybrid Benefit*, it's cheapest.

## Is it used?

**Reservations** → column **Utilization**. Goal: over 95 %.

With commands:

```bash
az reservations reservation-order list --query "[].{name:displayName, term:term, until:expiryDate}" --output table
az consumption reservation summary list --reservation-order-id <order-id> --grain monthly \
  --query "[].{month:usageDate, percent:avgUtilizationPercentage}" --output table
```

| Use is low because | What to do |
|---|---|
| VMs were made smaller or moved to another series | Exchange (see the new rule below), or trade for a savings plan |
| Scope is only one subscription | Set to *Shared*: costs nothing, works at once |
| VMs are off at night | The number was too high |

Turn on a **reservation utilization alert** under **Cost alerts**.

## Exchange and return

!!! warning "New rule from February 1, 2027"
    Reservations bought **after** this date can no longer be exchanged if a savings plan also covers the service. That includes virtual machines, App Service and SQL Database. Reservations bought before can be exchanged **one** more time. Returning them and trading them for a savings plan is still possible. So choose size and region even more carefully.

- **Return:** at most USD 50,000 in 12 months for each billing profile or enrollment. At present, Microsoft charges no fee.
- **Exchange** for another reservation of the same kind: the new one must be worth at least as much as the rest of the old one, and the term starts again.
- A reservation for computing can be exchanged for a savings plan, but **not back**.
- Some can't be returned, for example Red Hat, SUSE and prepaid plans.

## A reservation isn't a promise of capacity

It's a discount. It doesn't guarantee that a VM starts if the region is full. For that you need an *on-demand capacity reservation*. That costs like a running VM; both can be combined.

## Sources

- [Overview](https://learn.microsoft.com/azure/cost-management-billing/reservations/save-compute-costs-reservations)
- [Exchange and return](https://learn.microsoft.com/azure/cost-management-billing/reservations/exchange-and-refund-azure-reservations)
- [Flexibility](https://learn.microsoft.com/azure/virtual-machines/reserved-vm-instance-size-flexibility)
- [Capacity](https://learn.microsoft.com/azure/virtual-machines/capacity-reservation-overview)

## See also

- [Savings Plans](../savings-plans/index.md)
- [Advisor Recommendations](../advisor-recommendations/index.md)
