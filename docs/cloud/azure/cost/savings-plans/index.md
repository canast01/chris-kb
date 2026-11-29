---
tags:
  - azure
description: "Azure Compute Savings Plans provide discounts (up to 65%) in exchange for a consistent hourly compute spend commitment over 1 or 3 years. Unlike Reserved..."
---
# Savings Plans

<div class="kb-summary">
Azure Compute Savings Plans provide discounts (up to 65%) in exchange for a consistent hourly compute spend commitment over 1 or 3 years. Unlike Reserved Instances, savings plans apply automatically across VM families, regions, and compute services, giving more flexibility.

*Applies to: Azure*
</div>

## Cost Commitment Options

```d2
direction: right

decision: "Cost Optimisation\nDecision" {shape: rectangle}
stable: "stable" {shape: rectangle}
reservedInstance: "Reserved Instance\nup to 72% discount\nSKU + region locked" {shape: rectangle}
savingsPlan: "Savings Plan\nup to 65% discount\nflexible across SKU + region" {shape: rectangle}
paygo: "Pay-As-You-Go\nno commitment\nhighest cost" {shape: rectangle}
singleSKU: "singleSKU" {shape: rectangle}

decision -> stable
```

## Savings Plan vs Reserved Instances

| Dimension | Savings Plan | Reserved Instance |
|---|---|---|
| Commitment basis | Hourly spend (e.g., $10/hr) | Specific VM SKU and region |
| Flexibility | Any VM family, region, OS | Instance size flexible within family |
| Max discount | ~65 % | ~72 % |
| Best for | Diverse or shifting workloads | Stable, predictable single-SKU workloads |
| Covered services | VMs, AKS, Azure Functions Premium | VMs, SQL DB, Cosmos DB, Storage, etc. |

## Hourly Commitment

The commitment is expressed as a consistent hourly spend in USD. Azure applies the discounted rate to eligible compute usage up to the committed amount; usage beyond the commitment is billed at pay-as-you-go.

```bash
# List existing savings plan orders
az billing-benefits savings-plan-order list

# Show a specific savings plan order
az billing-benefits savings-plan-order show \
  --savings-plan-order-id <order-id>

# List savings plans (all orders you can access)
az billing-benefits savings-plan list

# Show a specific savings plan
az rest --method get \
  --url "https://management.azure.com/providers/Microsoft.BillingBenefits/savingsPlanOrders/<order-id>/savingsPlans/<savings-plan-id>?api-version=2026-06-01"
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/cli/azure/billing-benefits
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `(ResourceNotFound) The resource 'Microsoft.BillingBenefits/savingsPlanOrders/<order-id>' does not exist.` | Verify the savings plan order ID is correct and exists in your subscription using `az billing-benefits savings-plan-order list`. |
    | `(AuthorizationFailed) The client '<user-id>' with object id '<object-id>' does not have authorization to perform action 'Microsoft.BillingBenefits/savingsPlanOrders/read'.` | Ensure your Azure account has Billing Reader or Owner role assigned at the subscription or billing account scope. |
### Choosing the Right Hourly Commitment

```bash
# Use Advisor to get a recommended commitment amount
az advisor recommendation list \
  --category Cost \
  --query "[?contains(shortDescription.solution, 'savings plan')]" \
  --output table

# Query current spend by meter category to estimate the commitment baseline
az rest --method post \
  --url "https://management.azure.com/subscriptions/<subscription-id>/providers/Microsoft.CostManagement/query?api-version=2026-06-01" \
  --body '{
    "type": "Usage",
    "timeframe": "MonthToDate",
    "dataset": {
      "granularity": "None",
      "aggregation": {"totalCost": {"name": "PreTaxCost", "function": "Sum"}},
      "grouping": [{"type": "Dimension", "name": "MeterCategory"}]
    }
  }'
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/rest/api/cost-management/query/usage
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The subscription '<subscription-id>' could not be found.` | Replace `<subscription-id>` with your actual subscription ID from `az account show --query id -o tsv`. |
    | `InvalidApiVersionForOperation: The api-version '2021-10-01' does not support operations for this resource.` | Update the Azure CLI to the latest version with `az upgrade`. |
    | `No recommendations found matching the specified criteria.` | Ensure your subscription has been enrolled in Azure Advisor for at least 24 hours and has active compute resources. |
## Flexibility Scope

Savings plans apply across the breadth of Azure compute. The scope determines which subscriptions benefit.

| Scope | Description |
|---|---|
| Shared | Applies to all eligible compute across all subscriptions in the billing account |
| Single subscription | Applies only within the nominated subscription |
| Management group | Applies to all subscriptions in the management group |

```bash
# Update the scope of an existing savings plan
az rest --method patch \
  --url "https://management.azure.com/providers/Microsoft.BillingBenefits/savingsPlanOrders/<order-id>/savingsPlans/<savings-plan-id>?api-version=2026-06-01" \
  --body '{"properties": {"appliedScopeType": "Shared"}}'
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/rest/api/billingbenefits/savings-plan/update
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The savings plan order ID '<order-id>' does not exist or you do not have access to it.` | Verify the order ID is correct and you have appropriate permissions on the subscription using `az billing-benefits savings-plan-order list`. |
    | `Invalid appliedScopeType 'Shared'. Valid values are: 'Single', 'Shared', 'ManagementGroup'.` | Ensure the `--applied-scope-type` parameter uses one of the three valid scope types. |
    | `The savings plan cannot be updated because it is in 'Expired' status.` | Only active or pending savings plans can be updated; check the plan status with `az billing-benefits savings-plan list`. |
## Utilisation Monitoring

Monitor savings plan utilisation to ensure the committed hourly spend is being consumed.

```bash
# Get utilisation summary for a savings plan order
az rest --method get \
  --url "https://management.azure.com/providers/Microsoft.BillingBenefits/savingsPlanOrders/<order-id>/providers/Microsoft.CostManagement/benefitUtilizationSummaries?api-version=2026-06-01"
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/rest/api/cost-management/benefit-utilization-summaries/list-by-savings-plan-order
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The provided savings plan order ID is invalid or does not exist.` | Verify the order ID format and confirm it exists in your subscription using `az billing-benefits savings-plan-order list`. |
    | `AuthorizationFailed: The client 'user@example.com' with object id 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx' does not have authorization to perform action 'Microsoft.Consumption/savingsPlanOrders/read'.` | Ensure your Azure account has the Reader or Contributor role assigned on the subscription or savings plan resource. |
    | `--savings-plan-order-id: expected one argument` | Replace `<order-id>` with an actual savings plan order ID value (e.g., `spplan-12345678-1234-1234-1234-123456789012`). |
### Utilisation Benchmarks

| Utilisation % | Status | Action |
|---|---|---|
| > 90 % | Healthy | No action required |
| 75–90 % | Acceptable | Review scope; ensure all eligible subs are covered |
| 50–75 % | Warning | Reduce commitment at next renewal or expand scope |
| < 50 % | Critical | Investigate — workload may have been decommissioned |

## Combining Savings Plans and Reserved Instances

Savings plans and RIs can coexist. Azure applies the RI discount first (because it is more specific), then applies the savings plan discount to remaining eligible usage.

| Scenario | Recommendation |
|---|---|
| Stable VM fleet | Use RIs for the stable base; savings plan for variable remainder |
| Diverse or changing SKUs | Savings plan only — avoids RI exchange overhead |
| AKS node pools | Savings plan (VM family flexibility across node pool changes) |
| SQL Managed Instance | Reserved Instances (savings plan does not cover SQL MI) |

## Purchase Checklist

- Confirm baseline compute spend over the last 30–90 days.
- Identify what percentage is consistent (good for RI) vs variable (good for savings plan).
- Use Advisor recommendations for suggested commitment amount.
- Choose 1-year term unless workload stability for 3 years is confirmed.
- Set `Shared` scope unless subscription isolation is required for chargeback.
- Review utilisation after 7 days and adjust scope if utilisation is below 80 %.
