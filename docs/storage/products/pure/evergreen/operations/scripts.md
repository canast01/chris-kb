---
description: "Evergreen script pointers."
tags:
  - operations
  - pure

---
# Evergreen — Script Reference

<div class="kb-summary">
Where Evergreen scripts live: subscription and contract scripts are on the Scripts page; array scripts are on the FlashArray and FlashBlade pages.

*Applies to: Everpure (formerly Pure Storage) Evergreen//Forever, Evergreen//Foundation and Evergreen//Flex subscriptions (program terms as published in 2026)*
</div>

## Before you begin

<!-- b1-eg -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen pages: the [Evergreen Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html), the [Evergreen//Forever subscription page](https://www.everpuredata.com/products/evergreen-staas/forever/subscriptions.html), Everpure's Evergreen//Flex FAQ, and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence. Nothing was run on a real system.

```mermaid
flowchart LR
    S["Subscription scripts"] --> E["Evergreen Scripts"]
    A["Array scripts"] --> F["FlashArray, FlashBlade"]
```

- Earlier versions of this page had array scripts with fields that don't exist.

## Where to Go

| Script | Page |
|---|---|
| Contracts and renewals | [Evergreen Scripts](../scripts/index.md) |
| FlashArray checks | [FlashArray Scripts](../../flasharray/operations/scripts.md) |
| FlashBlade checks | [FlashBlade Scripts](../../flashblade/operations/scripts.md) |

---

## See also

- [Evergreen — Procedures](../procedures/)
- [Evergreen — CLI Reference](../cli-reference/)
- [Evergreen — Health Checks](../health-checks/)
