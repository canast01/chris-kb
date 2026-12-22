---
tags:
  - azure
description: "Azure Reserved Instances (RIs) offer significant discounts (up to 72%) over pay-as-you-go pricing in exchange for a 1-year or 3-year commitment..."
---
# Reservations

<div class="kb-summary">
Azure Reserved Instances (RIs) offer significant discounts (up to 72%) over pay-as-you-go pricing in exchange for a 1-year or 3-year commitment. Reservations apply to VMs, SQL Databases, Cosmos DB, Storage, and other services.

*Applies to: Azure*
</div>

## Reservation Discount Application

```d2
direction: down

p: "Buy a reservation\n1 or 3 years" {shape: rectangle}
s: "Choose the scope\nshared, management group,\nsubscription or resource group" {shape: rectangle}
q: "Does running usage match\nthe reservation this hour?" {shape: diamond}
d: "Discount applied\nautomatically" {shape: rectangle}
u: "That hour is lost\nIt does not carry over" {shape: rectangle}
r: "Often unused?\nChange the scope, exchange or refund" {shape: rectangle}

p -> s
s -> q
q -> d: "Yes"
q -> u: "No"
u -> r
```

## RI Purchasing

Reservations are purchased at the billing account or subscription level. The reservation scope determines which subscriptions benefit from the discount.

You can refund a reservation, but the total cancelled commitment can't pass 50,000 USD in any 12 months for a billing profile or enrollment. Exchanges are changing: for services that savings plans support, such as virtual machines, reservations bought after February 1, 2027 can't be exchanged. Those bought before then keep one final exchange. See [Microsoft's exchange and refund rules](https://learn.microsoft.com/azure/cost-management-billing/reservations/exchange-and-refund-azure-reservations).

```bash
# List available reservation orders
az reservations reservation-order list \
  --output table

# Show details of a specific reservation order
az reservations reservation-order show \
  --reservation-order-id <order-id>

# List reservations within an order
az reservations reservation list \
  --reservation-order-id <order-id> \
  --output table

# Show a specific reservation
az reservations reservation show \
  --reservation-order-id <order-id> \
  --reservation-id <reservation-id>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The provided reservation order ID '<order-id>' does not exist.` | Replace `<order-id>` with a valid reservation order ID from the `az reservations reservation-order list` output. |

### Purchase Workflow

Reservations are purchased through the Azure portal or REST API. The CLI is used primarily for post-purchase management (listing, scope changes, exchange/refund).

| Step | Action |
|---|---|
| 1. Identify candidates | Use Advisor recommendations to find VMs suitable for RIs |
| 2. Validate workload | Confirm VM runs 24/7 with consistent SKU requirements |
| 3. Choose term | 1-year (~40% savings) vs 3-year (~72% savings) |
| 4. Choose scope | Shared (all subscriptions) vs single subscription |
| 5. Purchase | Portal → Reservations → Add |
| 6. Monitor utilisation | Check within 7 days; low utilisation = misconfigured scope |

## Reservation Scope

Scope determines which Azure usage the reservation discount is applied to.

| Scope | Description |
|---|---|
| Shared | Applies across all subscriptions in the billing account/enrolment |
| Single subscription | Applies only to the nominated subscription |
| Single resource group | Applies only to VMs in the nominated resource group |
| Management group | Applies to all subscriptions in the management group |

```bash
# Update the scope of an existing reservation
az reservations reservation update \
  --reservation-order-id <order-id> \
  --reservation-id <reservation-id> \
  --applied-scope-type Shared
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `InvalidParameterValue: The provided reservation order ID is invalid or not found.` | Verify the reservation order ID exists in your subscription using `az reservations reservation-order list`. |
    | `BadRequest: Cannot change scope type from Single to Shared when reservation has applied scopes defined.` | Remove existing applied scopes first using `az reservations reservation update --applied-scopes ""` before changing scope type. |

## Exchange and Refund

Reservations can be exchanged for a different SKU or region, or refunded (Microsoft does not currently charge an early termination fee, but may charge 12% in future; the total canceled commitment cannot exceed USD 50,000 in a rolling 12-month window per billing profile or enrollment; see the [exchange and refund policy](https://learn.microsoft.com/en-us/azure/cost-management-billing/reservations/exchange-and-refund-azure-reservations)).

```bash
# Get the reservation details needed before an exchange
az reservations reservation show \
  --reservation-order-id <order-id> \
  --reservation-id <reservation-id> \
  --query "{SKU:sku.name, Scope:properties.appliedScopeType, Quantity:properties.quantity, ExpiryDate:properties.expiryDate}"

# Exchanges and refunds are processed via the portal or REST API
# REST endpoint: POST /providers/Microsoft.Capacity/exchange?api-version=2022-11-01
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The provided reservation order ID '<order-id>' is invalid or does not exist.` | Verify the reservation order ID by running `az reservations reservation-order list` and copy the exact ID from the output. |

## Utilisation Monitoring

Low utilisation means the discount is being wasted. Track utilisation and act quickly if it drops below 80%.

```bash
# Get utilisation summary for all reservations
az consumption reservation summary list \
  --reservation-order-id <order-id> \
  --grain daily \
  --output table

# Get detail-level utilisation
az consumption reservation detail list \
  --reservation-order-id <order-id> \
  --start-date 2026-05-01 \
  --end-date 2026-05-07 \
  --output table
```

### Utilisation Thresholds

| Utilisation % | Status | Action |
|---|---|---|
| > 95 % | Healthy | No action |
| 80–95 % | Acceptable | Monitor; consider scope widening |
| 60–80 % | Warning | Review scope or consider exchange |
| < 60 % | Critical | Exchange or refund; investigate misconfiguration |

## Reservation Best Practices

- Purchase RIs only for stable, predictable workloads — not dev/test or auto-scaled services with variable SKUs.
- Start with `Shared` scope to maximise coverage across all subscriptions.
- Set a calendar reminder at 90 days before expiry to decide on renewal or exchange.
- Review Advisor's RI recommendations monthly — it surfaces new candidates as workloads stabilise.
- Track savings using the amortised cost export to quantify RI benefit over pay-as-you-go.
