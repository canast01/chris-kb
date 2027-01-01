---
description: "Evergreen subscriptions explained: ownership, Ever Modern, Ever Agile, Capacity Consolidation and Flex, from Everpure's program terms."
tags:
  - architecture
  - pure

---
# Evergreen — How It Works

<div class="kb-summary">
How Evergreen works: with Evergreen//Forever and //Foundation you own a FlashArray or FlashBlade and subscribe to software, support and upgrades; Ever Modern brings new controllers or blades with each 3-year renewal (6 years for the //E family); Evergreen//Flex adds usage-based pricing on owned hardware.

*Applies to: Everpure (formerly Pure Storage) Evergreen//Forever, Evergreen//Foundation and Evergreen//Flex subscriptions (program terms as published in 2026)*
</div>

## Overview

<!-- b1-eg -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen pages: the [Evergreen Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html), the [Evergreen//Forever subscription page](https://www.everpuredata.com/products/evergreen-staas/forever/subscriptions.html), Everpure's Evergreen//Flex FAQ, and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_b: "Buy and own\nthe array"
n_s: "Evergreen subscription"
n_m: "Ever Modern\non renewal"
n_a: "Ever Agile,\ntrade-in credits"
n_b -> n_s
n_s -> n_m
n_s -> n_a
```

- Earlier versions of this page said Evergreen is a hardware lease, that it covers FlashArray only,
  and that Flex adds blade swaps for FlashBlade. Those are wrong; see below.

## Subscription Types

| Subscription | Hardware | How you pay |
|---|---|---|
| Evergreen//Forever | You buy and own the FlashArray or FlashBlade//S | Purchase plus a subscription for support, software and upgrades |
| Evergreen//Foundation | You own it | Covered by the same Program Description, except where it says otherwise |
| Evergreen//Flex | You buy and own it, at a discount | A reserve commitment plus on-demand use above it |
| Evergreen//One | Everpure owns it | Storage as a service ([Evergreen//One](../../evergreen-one/index.md)) |

## What Forever Includes

| Benefit | What it means |
|---|---|
| Ever Modern | New controllers (FlashArray) or blades (FlashBlade) every 3 years when you renew for another 3 years, at no extra cost; every 6 years for the //E family |
| Ever Agile | Trade-in credit when you swap to a different model |
| Capacity Consolidation | Trade-in credit for owned storage: up to 50% of the new capacity expansion and up to 25% of the Forever subscription |
| Forever Component Replacement | Failed components replaced |
| Support | Premium proactive and predictive support |
| Renewal | Flat & Fair renewal pricing |

Sources: [Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html), [Evergreen//Forever](https://www.everpuredata.com/products/evergreen-staas/forever/subscriptions.html).

## Verify

- You can name your subscription type and next renewal date

---

## See also

- [Evergreen — Design Standards](../design-standards/)
- [Evergreen — Integrations](../integrations/)
