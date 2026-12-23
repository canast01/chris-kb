---
tags:
  - azure
  - cost
description: "Azure cost analysis: find what became more expensive, the right view, amortized costs, queries with REST, unused resources, and why numbers differ from the bill."
---
# Azure Cost Management

<div class="kb-summary">
Cost analysis answers: where does the money go, and what has changed? It's free for Azure costs.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

u: "Usage\n(8 to 24 hours later)"
c: "Cost Management"
v: "Views and charts"
b: "Budgets"
e: "Export to storage"

u -> c
c -> v
c -> b
c -> e
```

## What became more expensive?

1. **Cost Management** → choose the right **scope** at the top: billing account, management group, subscription or resource group.
2. **Cost analysis** → **Smart views** → **Services**. The column on the right shows the change.
3. Open the service, then the resource group, then the resource.
4. Look in the [Activity Log](../../monitoring/activity-log/index.md) at what was created or changed on this day.

Ten minutes are usually enough to find the reason.

## The right settings

| Setting | Choose |
|---|---|
| Actual or amortized cost | **Actual** to compare with the bill. **Amortized** to compare months, because a reservation is spread over its time |
| Group by | Service, resource group, or tag |
| Granularity | Daily to find a jump, monthly for trends |

Save a view and share it with the team, or have it sent by mail: **Subscribe**.

## With a query

There's no good command in the CLI for costs of today. Use the REST interface:

```bash
cat > q.json <<'EOF'
{
  "type": "ActualCost",
  "timeframe": "MonthToDate",
  "dataset": {
    "granularity": "None",
    "aggregation": { "total": { "name": "Cost", "function": "Sum" } },
    "grouping": [ { "type": "Dimension", "name": "ResourceGroupName" } ]
  }
}
EOF
az rest --method post --body @q.json \
  --url 'https://management.azure.com/subscriptions/<subscription-id>/providers/Microsoft.CostManagement/query?api-version=2026-06-01' \
  --query "sort_by(properties.rows, &[0])" --output table
```

If you ask too often, you get `429`. For regular evaluation, use an [export](../cost-management-billing/index.md#export-every-day).

## What isn't used?

In **Resource Graph Explorer**:

Disks that belong to no VM:

```kusto
resources
| where type == "microsoft.compute/disks" and properties.diskState == "Unattached"
| project name, resourceGroup, subscriptionId, GB = properties.diskSizeGB, sku = sku.name, since = properties.timeCreated
```

Public addresses without a use:

```kusto
resources
| where type == "microsoft.network/publicipaddresses" and isnull(properties.ipConfiguration) and isnull(properties.natGateway)
| project name, resourceGroup, subscriptionId, sku = sku.name
```

VMs that are off but still cost:

```kusto
resources
| where type == "microsoft.compute/virtualmachines"
| where properties.extended.instanceView.powerState.code == "PowerState/stopped"
| project name, resourceGroup, subscriptionId
```

Ask the owner before you delete something. Take a snapshot of disks: it costs much less than the disk.

## Rights

**Cost Management Reader** at the subscription is enough. With an Enterprise Agreement, an administrator must also allow that owners see prices. Otherwise everything shows 0 or "no access".

## Why do the numbers differ?

| Difference | Reason |
|---|---|
| Today and yesterday are too low | Usage arrives after 8 to 24 hours |
| Portal and invoice | Tax, credits, Marketplace, other period |
| Month changes afterwards | Until about 72 hours after the end of the month, usage can still arrive |
| Costs without a resource group | Reservations, support, some Marketplace offers |

## Sources

- [Cost analysis](https://learn.microsoft.com/azure/cost-management-billing/costs/quick-acm-cost-analysis)
- [How the data arrives](https://learn.microsoft.com/azure/cost-management-billing/costs/understand-cost-mgt-data)
- [Query interface](https://learn.microsoft.com/rest/api/cost-management/query/usage)

## See also

- [Budgets](../budgets/index.md)
- [Cost Management and Billing](../cost-management-billing/index.md)
