---
tags:
  - operations
  - pure
description: "Evergreen has no commands of its own. Use the array commands for the array, and the Pure1 REST API for contracts and subscriptions."
---
# Evergreen — CLI and API Reference

<div class="kb-summary">
Evergreen has no commands of its own. Here is where to look.

*Applies to: Everpure (formerly Pure Storage) Evergreen//Forever, Foundation and Flex*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
w: "What do\nyou need?" {shape: diamond}
a: "The array:\nits own CLI"
p: "The contract:\nPure1 API"
w -> a
w -> p
```
## Before you begin

- Evergreen is a **contract**, and not software on the array

## Commands for the Array

- [FlashArray CLI](../../flasharray/operations/cli-reference.md)
- [FlashBlade CLI](../../flashblade/operations/cli-reference.md)

## Pure1 API for the Contract

All paths start with `/api/1.7`.

| Path | What you get |
|---|---|
| `/arrays/support-contracts` | array, start and end: `resource`, `start_date`, `end_date` |
| `/subscriptions` | `service`, such as `Evergreen//Flex`, `status`, `expiration_date` |
| `/subscription-licenses` | `reservation`, `usage`, `average_on_demand` |
| `/recommendations/support-contract-renewal` | advice about renewals |

Ready scripts: [Contracts that end soon](scripts.md#contracts-ending-soon).

Sources: [Evergreen Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html), Pure1 REST API 1.7. Your own contract counts first. Nothing was run on a real system.

## See also

- [Scripts](scripts.md)
- [Health Checks](health-checks.md)
- [Procedures](procedures.md)
