---
description: "Evergreen design and planning standards."
tags:
  - architecture
  - pure

---
# Evergreen — Design Standards

<div class="kb-summary">
Evergreen planning standards: record each array's subscription type and renewal date, plan Ever Modern controller upgrades around renewals, size Flex reserves from forecasts (at least 30% of effective capacity), and keep phone home on so Everpure can support the array.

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
n_r: "Renewal dates"
n_m: "Ever Modern plan"
n_f: "Flex reserve"
n_r -> n_m
n_m -> n_f
```

## Standards

| Area | Standard |
|---|---|
| Records | Subscription type and renewal date for every array |
| Upgrades | Plan Ever Modern controller or blade upgrades with each 3-year renewal |
| Flex reserve | At least 30% of total effective capacity at purchase; raise it when use stays above it |
| Flex pooling | Capacity can move between Flex arrays of the same product family in the same site |
| Telemetry | Phone home on, so Pure1 and Everpure support see the array |

## Verify

- Every array has a recorded renewal date and plan

---

## See also

- [Evergreen — How It Works](../how-it-works/)
- [Evergreen — Integrations](../integrations/)
