---
tags:
  - azure
description: "Azure Cost Management supports multiple alert types to notify teams of unexpected or excessive spending. Alerts complement budgets and provide..."
---
# Cost Alerts

<div class="kb-summary">
Azure Cost Management supports multiple alert types to notify teams of unexpected or excessive spending. Alerts complement budgets and provide finer-grained visibility into spend anomalies.

*Applies to: Azure*
</div>

## Cost Alert Types Overview

![Cost Alert Types Overview](../../../../assets/cloud-azure-cost-cost-alerts-mermaid-svg.svg)

## Alert Types

| Alert Type | Trigger | Configuration |
|---|---|---|
| Budget alerts | Spend crosses a budget threshold | Defined on the budget object |
| Anomaly alerts | ML-detected unusual spend pattern | Enabled per subscription in Cost Management |
| Credit alerts | Azure credit balance falls below threshold | EA/MCA accounts only |
| Department quota alerts | Department quota approaching | EA accounts only |

## Anomaly Alerts

Anomaly detection uses machine learning to identify spend spikes that deviate from historical patterns. No manual threshold is required — Azure learns the baseline automatically.

```bash
# List existing cost alerts on a scope
az rest --method get \
  --url "https://management.azure.com/subscriptions/<subscription-id>/providers/Microsoft.CostManagement/alerts?api-version=2026-06-01"

# Show a specific alert
az rest --method get \
  --url "https://management.azure.com/subscriptions/<subscription-id>/providers/Microsoft.CostManagement/alerts/<alert-id>?api-version=2026-06-01"

# Dismiss an alert
az rest --method patch \
  --url "https://management.azure.com/subscriptions/<subscription-id>/providers/Microsoft.CostManagement/alerts/<alert-id>?api-version=2026-06-01" \
  --body '{"properties": {"status": "Dismissed"}}'
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/rest/api/cost-management/alerts
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFound: The resource 'alert-id' does not exist` | Verify the alert ID is correct with the list command above and copy the exact alert `name` value. |

### Anomaly Alert Properties

| Property | Description |
|---|---|
| Detection confidence | Low / Medium / High |
| Affected service | Azure service with the spike |
| Spike amount | Estimated overspend vs baseline |
| Detection date | When the anomaly was identified |
| Affected period | Start and end of the anomalous window |

## Budget Alerts

Budget alerts are the most commonly used cost alert type. They fire based on percentage thresholds against a named budget.

```bash
# List all budget-linked alerts on a subscription
az rest --method get \
  --url "https://management.azure.com/subscriptions/<subscription-id>/providers/Microsoft.CostManagement/alerts?api-version=2026-06-01" \
  --query "value[?properties.definition.type=='Budget']"

# View notification config on a budget
az consumption budget show \
  --budget-name "monthly-sub-budget" \
  --query "notifications"
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/rest/api/cost-management/alerts
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: (ResourceNotFound) The resource 'subscriptions/<subscription-id>/providers/Microsoft.Consumption/budgets/monthly-sub-budget' could not be found.` | Verify the budget name and subscription ID are correct using `az consumption budget list`. |

## Alert Channels

Alerts are delivered through one or more of the following channels:

| Channel | Configuration |
|---|---|
| Email (direct) | List of email addresses on the budget notification |
| Action Group | Azure Monitor Action Group (email, SMS, webhook, Logic App) |
| Azure Monitor alerts | Via diagnostic settings and metric alert rules |

```bash
# Create an Action Group with email and webhook receivers
az monitor action-group create \
  --resource-group rg-finops \
  --name ag-cost-critical \
  --short-name cost-crit \
  --action email finops-lead finops@example.com \
  --action webhook cost-webhook https://hooks.example.com/cost-alert

# List Action Groups in the finops resource group
az monitor action-group list \
  --resource-group rg-finops \
  --output table
```

## Threshold Configuration

For budget-based alerts the threshold is a percentage of the budget amount. Thresholds should be set in tiers to give progressive warning.

| Threshold % | Threshold Type | Recipient | Purpose |
|---|---|---|---|
| 70 % | Forecasted | Team lead | Early awareness |
| 90 % | Forecasted | Team lead + FinOps | Time to investigate |
| 80 % | Actual | Team lead | Confirmed trending high |
| 100 % | Actual | Team lead + FinOps + Management | Budget breached |

## Alert State Management

Alerts have a state of `Active`, `Overridden`, `Resolved`, or `Dismissed`. Dismissed alerts are suppressed until the next billing period resets.

```bash
# List active alerts only
az rest --method get \
  --url "https://management.azure.com/subscriptions/<subscription-id>/providers/Microsoft.CostManagement/alerts?api-version=2026-06-01" \
  --query "value[?properties.status=='Active']"
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/rest/api/cost-management/alerts
```

## Alert Best Practices

- Always pair anomaly detection with a budget alert — anomaly detection catches unexpected spikes; budgets catch slow overruns.
- Route alerts to a shared team mailbox and an Action Group webhook so alerts are never missed during holidays.
- Review dismissed alerts monthly — a pattern of dismissals may indicate a budget that needs updating.
- Test alert delivery by temporarily lowering the budget threshold to a value already exceeded, then restore after confirming receipt.
