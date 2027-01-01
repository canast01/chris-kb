---
description: "Evergreen install and upgrade pointers."
tags:
  - operations
  - pure

---
# Evergreen — Install and Upgrade

<div class="kb-summary">
Installing and upgrading under Evergreen: Everpure or a partner installs the array; Purity upgrades follow the product pages; Ever Modern controller upgrades come with each 3-year renewal and need no data migration.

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
n_i: "Install"
n_p: "Purity upgrades"
n_m: "Ever Modern"
n_i -> n_p
n_p -> n_m
```

## Where to Go

| Task | Page |
|---|---|
| Purity//FA upgrades | [FlashArray Install and Upgrade](../../flasharray/operations/install-upgrade.md) |
| Purity//FB upgrades | [FlashBlade Install and Upgrade](../../flashblade/operations/install-upgrade.md) |
| Controller upgrades | [Controller Upgrades (Ever Modern)](../controller-upgrades/index.md) |

---

## See also

- [Evergreen — Procedures](../procedures/)
- [Evergreen — Health Checks](../health-checks/)
