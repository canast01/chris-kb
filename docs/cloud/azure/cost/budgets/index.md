---
tags:
  - azure
  - cost
description: "Azure budgets: create one for each subscription, sensible thresholds, forecast alerts, start an action, why warnings come late, and roll out to many subscriptions."
---
# Budgets

<div class="kb-summary">
A budget sends a message when you spend more than planned. It doesn't stop anything.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

c: "Costs\n(8 to 24 hours old)"
b: "Budget\n(checked once a day)"
m: "Mail to the team"
a: "Action group:\nticket, automation"

c -> b
b -> m
b -> a
```

!!! warning "A budget isn't a limit"
    Everything keeps running, even at 500 %. And it's slow: costs are 8 to 24 hours old, and the budget is checked once a day. A mistake can run for two days before the mail comes.

## Good thresholds

| Threshold | Kind | Who | What to do |
|---|---|---|---|
| 80 % | Actual | Team | Look |
| 100 % | **Forecast** | Team and its leader | There's still time to act. This is the most useful one |
| 100 % | Actual | The same, and accounting | Explain |
| 120 % | Actual | Management | Decide |

As the amount, take the average of the last three months plus 10 %. A budget that's exceeded each month is ignored.

## Create

In the portal: **Cost Management** → **Budgets** → **Add**. For many subscriptions, better as a file. `budget.bicep`:

```bicep
targetScope = 'subscription'

param amount int
param contact string
param startDate string // first day of a month, for example 2027-01-01

resource budget 'Microsoft.Consumption/budgets@2024-08-01' = {
  name: 'monthly'
  properties: {
    category: 'Cost'
    amount: amount
    timeGrain: 'Monthly'
    timePeriod: { startDate: startDate }
    notifications: {
      actual80: {
        enabled: true
        operator: 'GreaterThan'
        threshold: 80
        thresholdType: 'Actual'
        contactEmails: [ contact ]
      }
      forecast100: {
        enabled: true
        operator: 'GreaterThan'
        threshold: 100
        thresholdType: 'Forecasted'
        contactEmails: [ contact ]
      }
    }
  }
}
```

```bash
az deployment sub create --location westeurope --template-file budget.bicep \
  --parameters amount=2000 contact=team-shop@example.com startDate=2027-01-01
```

Without an end date, a budget from a file runs for ten years. In the portal, look at the date: after it, the budget is silent.

## Where?

| Level | For |
|---|---|
| Subscription | Always |
| Resource group | Projects in a shared subscription |
| Management group | Department |
| With a filter on a tag | Application across several subscriptions |

## Let something happen

A budget can start an **action group** (for subscriptions and resource groups): ticket, Teams, or an automation that stops test VMs. **Never stop production automatically.** For Sandbox it's a good idea.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| No mail | Address is wrong, spam, budget has ended | Sender is `azure-noreply@microsoft.com` |
| Can't be created | No rights to see costs (EA) | [Rights](../cost-management/index.md#rights) |
| Warning at the start of the month | Reservation was paid at once | Use the forecast, or plan for the month |
| Amount is in another currency | Always the currency of the contract | |

## Sources

- [Create budgets](https://learn.microsoft.com/azure/cost-management-billing/costs/tutorial-acm-create-budgets)
- [Bicep reference](https://learn.microsoft.com/azure/templates/microsoft.consumption/budgets)
- [Start an automation](https://learn.microsoft.com/azure/cost-management-billing/manage/cost-management-budget-scenario)

## See also

- [Cost Alerts](../cost-alerts/index.md)
- [Azure Cost Management](../cost-management/index.md)
