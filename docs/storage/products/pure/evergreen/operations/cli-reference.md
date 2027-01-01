---
description: "Pointers to array command references."
tags:
  - operations
  - pure

---
# Evergreen — Array Command Pointers

<div class="kb-summary">
Evergreen doesn't change how you manage the array; FlashArray and FlashBlade commands are on their own pages, and subscription data comes from Pure1.

*Applies to: Everpure (formerly Pure Storage) Evergreen//Forever, Evergreen//Foundation and Evergreen//Flex subscriptions (program terms as published in 2026)*
</div>

## Before you begin

<!-- b1-eg -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen pages: the [Evergreen Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html), the [Evergreen//Forever subscription page](https://www.everpuredata.com/products/evergreen-staas/forever/subscriptions.html), Everpure's Evergreen//Flex FAQ, and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_e: "Evergreen"
n_f: "FlashArray CLI"
n_b: "FlashBlade CLI"
n_e -> n_f
n_e -> n_b
```

- Earlier versions of this page copied hundreds of array commands, some invented. They now live
  on the product pages.

## Where to Go

| Need | Page |
|---|---|
| FlashArray commands | [FlashArray CLI Reference](../../flasharray/operations/cli-reference.md) |
| FlashBlade commands | [FlashBlade CLI Reference](../../flashblade/operations/cli-reference.md) |
| Subscription data | [API Reference](../cli-reference/index.md) |

---

## See also

- [Evergreen — Procedures](../procedures/)
- [Evergreen — Scripts](../scripts/)
- [Evergreen — Health Checks](../health-checks/)
