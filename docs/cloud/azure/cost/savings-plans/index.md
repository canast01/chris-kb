---
tags:
  - azure
  - cost
description: "Azure savings plans for compute: what they cover, how the hourly amount works with an example, find the right amount, check use, and what can't be undone."
---
# Savings Plans

<div class="kb-summary">
With a savings plan, you promise to spend a certain amount each hour on computing. In return, Azure gives a discount, no matter which size or region.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

h: "Computing costs\nof one hour"
r: "1. Reservations"
s: "2. Savings plan\nup to your amount"
p: "3. Rest at the\nnormal price"

h -> r -> s -> p
```

!!! danger "It can't be undone"
    You **can't** cancel, return or exchange a savings plan. Once bought, you pay for one or three years. So start small.

## What it covers

| Yes | No |
|---|---|
| Virtual machines and scale sets, in almost all series and regions | Windows and SQL licenses |
| App Service | Disks, network, backup |
| Azure Functions (Premium), Container Apps, Container Instances, dedicated hosts | Marketplace |

There's a separate savings plan for **databases**: Azure SQL Database, SQL Managed Instance, PostgreSQL, MySQL, Cosmos DB and others.

## How the amount works

You promise, for example, 5 USD per hour, measured in **discounted** prices.

| Hour | Costs with discount | What happens |
|---|---|---|
| Tuesday, 10:00 | 8 USD | 5 are covered. The rest costs the normal price |
| Sunday, 03:00 | 3 USD | You still pay 5. **2 USD are lost** |

Unused money doesn't move to the next hour. So don't look at the average, but at the **quiet hours**.

## The right amount

1. First switch off, make smaller, and buy reservations for what doesn't change.
2. **Savings plans** → **Add**, or **Advisor** → **Cost**: Azure recommends an amount from the last 7, 30 or 60 days.
3. Look in cost analysis at nights and weekends: how high are the computing costs then, after the discount? Not more than that.
4. Buy about 70 % of it. Look at the use for a month, then buy a second plan. Several plans add up.

## Buy

| Setting | Advice |
|---|---|
| Scope | **Shared** or management group |
| Term | 3 years gives more discount, 1 year less risk |
| Payment | Monthly costs the same |
| Renewal | Off, and a date in the calendar |

Let a second person check amount, currency and "per hour" before the last click. 50 instead of 5 costs almost 400,000 USD more in one year.

## Is it used?

**Savings plans** → **Utilization**: goal 100 %, at least 95 %. Look at **coverage** too: how much of your computing costs has a discount at all? 70 to 80 % is a good value.

If the use is under 95 %: set the scope to *Shared*. That's the only thing you can still change. Then don't buy anything new until it's full.

## Sources

- [Overview](https://learn.microsoft.com/azure/cost-management-billing/savings-plan/savings-plan-compute-overview)
- [Plan or reservation?](https://learn.microsoft.com/azure/cost-management-billing/savings-plan/decide-between-savings-plan-reservation)
- [The right amount](https://learn.microsoft.com/azure/cost-management-billing/savings-plan/choose-commitment-amount)
- [No cancellation](https://learn.microsoft.com/azure/cost-management-billing/savings-plan/cancel-savings-plan)

## See also

- [Reservations](../reservations/index.md)
- [Azure Cost Management](../cost-management/index.md)
