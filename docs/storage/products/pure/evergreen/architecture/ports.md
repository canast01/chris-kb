---
description: "Evergreen network requirements."
tags:
  - evergreen
  - pure-storage
  - networking
  - firewall
  - ports

---
# Evergreen — Ports and Network Requirements

<div class="kb-summary">
Evergreen has no network ports of its own; the arrays need phone home (outbound HTTPS to Everpure) so support, Pure1 and upgrades work. Array ports are on the FlashArray and FlashBlade pages.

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
n_a: "Array"
n_e: "Everpure"
n_a -> n_e: "phone home"
```

## Requirements

| Flow | Notes |
|---|---|
| Phone home | Outbound HTTPS from each array, direct or by proxy |
| Array ports | [FlashArray ports](../../flasharray/architecture/ports.md), [FlashBlade ports](../../flashblade/architecture/ports.md) |

Earlier versions of this page listed ports we couldn't verify; they've been removed.

## Verify

- Each array phones home

---

## See also

- [Pure Storage Evergreen — Architecture](../how-it-works/)
