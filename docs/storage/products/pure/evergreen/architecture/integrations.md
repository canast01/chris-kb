---
description: "Evergreen integrations with Pure1."
tags:
  - architecture
  - pure

---
# Evergreen — Integrations

<div class="kb-summary">
Evergreen data in tools: Pure1 Manage shows assets, subscriptions and renewal recommendations; the Pure1 REST API exposes support contracts, subscriptions, licenses, assets and support-contract renewal recommendations.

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
n_a: "Arrays"
n_p: "Pure1"
n_api: "/arrays/support-contracts,\n/subscriptions"
n_a -> n_p
n_p -> n_api
```

- Earlier versions of this page used Purity CLI commands; array commands belong on the
  [FlashArray](../../flasharray/operations/cli-reference.md) and
  [FlashBlade](../../flashblade/operations/cli-reference.md) pages.

## Pure1 API 1.7

| Need | Path |
|---|---|
| Support contract dates per array | `/arrays/support-contracts` |
| Flex and other subscriptions | `/subscriptions`, `/subscription-licenses`, `/subscription-assets` |
| Renewal recommendations | `/recommendations/support-contract-renewal` |

## Verify

- Pure1 lists every array with a contract

---

## See also

- [Evergreen — How It Works](../how-it-works/)
- [Evergreen — Design Standards](../design-standards/)
