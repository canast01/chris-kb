---
tags:
  - azure
  - cost
description: "Azure cost alerts: anomaly detection for each subscription, all kinds of cost alerts, what to do when one arrives, common causes, and stolen accounts."
---
# Cost Alerts

<div class="kb-summary">
A budget notices that the month becomes too expensive. An anomaly alert notices that yesterday was unusual. You need both.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

d: "Costs of the day"
f: "Expected from\nthe last 60 days"
c: "Much higher\nor lower?"
m: "Mail"

d -> c
f -> c
c -> m
```

## Which ones are there?

| Kind | Comes when | Set up |
|---|---|---|
| **Anomaly** | A day is unusual | Yes, for each subscription |
| [Budget](../budgets/index.md) | A threshold is reached | Yes |
| Credit | 90 % and 100 % of the prepayment (EA) are used | By itself |
| Department quota | A department reaches its limit (EA) | In the EA settings |
| Reservation use | A reservation isn't used enough | Yes |

## Set up the anomaly alert

**Cost Management** → scope: the subscription → **Cost alerts** → **Add** → **Anomaly**. Enter a group address. You need the role **Cost Management Contributor**. Two things make it stop without a message:

- The rule has an **end date**. Put it in the calendar.
- It works with the rights of the person who **created** it. If they leave, no more mails come.

For many subscriptions as a file:

```bicep
targetScope = 'subscription'

param contact string
param startDate string // 2027-01-01T00:00:00Z
param endDate string   // 2027-12-31T00:00:00Z

resource anomaly 'Microsoft.CostManagement/scheduledActions@2026-06-01' = {
  name: 'anomaly'
  kind: 'InsightAlert'
  properties: {
    displayName: 'Unusual costs'
    status: 'Enabled'
    viewId: '${subscription().id}/providers/Microsoft.CostManagement/views/ms:DailyAnomalyByResourceGroup'
    notification: {
      subject: 'Azure: unusual costs'
      to: [ contact ]
    }
    schedule: {
      frequency: 'Daily'
      startDate: startDate
      endDate: endDate
    }
  }
}
```

The check runs 36 hours after the end of the day. So it isn't fast either.

## An alert has arrived

1. Open the link in the mail. Which resource group, which service?
2. Look in the [Activity Log](../../monitoring/activity-log/index.md): who created something on this day?
3. Ask the team. Planned? Then note it, finished.
4. Not planned? Stop it or make it smaller, and find out why it was possible.

| Common cause | Prevent |
|---|---|
| Test with a large or GPU size forgotten | Policy: only allowed sizes |
| Somebody turned on debug logs | [Daily limit](../../monitoring/log-analytics/index.md#what-fills-it) |
| Copy job between regions | Plan the traffic |
| Scale set grew and didn't shrink | Set a maximum |
| Snapshots every hour, never deleted | Policy with a lifetime |

!!! danger "Many large VMs in regions you don't use?"
    That's almost always a **stolen account** that calculates crypto coins. Act now: disable the account, stop the VMs, and follow [An attack?](../../security/index.md#an-attack). Open a support request, also because of the costs. Allowed regions by policy and a low quota limit the damage.

## Sources

- [All alerts](https://learn.microsoft.com/azure/cost-management-billing/costs/cost-mgt-alerts-monitor-usage-spending)
- [Unusual costs](https://learn.microsoft.com/azure/cost-management-billing/understand/analyze-unexpected-charges)
- [Bicep reference](https://learn.microsoft.com/azure/templates/microsoft.costmanagement/scheduledactions)

## See also

- [Budgets](../budgets/index.md)
- [Azure Alerts](../../monitoring/alerts/index.md)
