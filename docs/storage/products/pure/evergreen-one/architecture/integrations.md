---
description: "Evergreen//One integrations with Pure1 and the Pure1 REST API."
tags:
  - architecture
  - pure

---
# Evergreen//One — Integrations

<div class="kb-summary">
Evergreen//One integrations: Pure1 Manage for subscriptions, usage and SLA reports; the Pure1 REST API for subscriptions, licenses, assets and invoices; Everpure Edge Services on the arrays; and Workload Planner for growth forecasts.

*Applies to: Everpure (formerly Pure Storage) Evergreen//One storage-as-a-service (Product Guide and Terms of Use as published in 2026)*
</div>

## Overview

<!-- b1-e1 -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen//One [Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html) and [Terms of Use](https://www.everpuredata.com/legal/evergreen-one-terms-of-use.html), Everpure's documentation at [support.everpuredata.com](https://support.everpuredata.com) and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence; terms change, so check the current guide. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Arrays,\nEdge Services"
n_p: "Pure1"
n_api: "/subscriptions,\n/subscription-licenses"
n_a -> n_p
n_p -> n_api
```

- Earlier versions of this page showed array CLI and esxcli commands, which belong to the
  FlashArray and VMware pages, not to the subscription.

## Integrations

| Integration | Use |
|---|---|
| Pure1 Manage | Subscription, usage, SLA and invoice views |
| Pure1 REST API 1.7 | `/subscriptions`, `/subscription-licenses`, `/subscription-assets`, `/invoices` |
| Everpure Edge Services | Required on the arrays for the SLAs |
| Workload Planner | Forecast growth that the 25% buffer covers |

## Verify

- Usage in Pure1 matches what you expect

---

## See also

- [Evergreen//One — How It Works](../how-it-works/)
- [Evergreen//One — Design Standards](../design-standards/)
