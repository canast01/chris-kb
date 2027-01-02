---
tags:
  - architecture
  - pure
description: "See Evergreen contracts, subscriptions and renewals in Pure1, and read them with the Pure1 REST API for a monthly report."
---
# Evergreen — Integrations

<div class="kb-summary">
See your contracts and renewals in Pure1, and read them with a script.

*Applies to: Everpure (formerly Pure Storage) Evergreen//Forever, Foundation and Flex*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Arrays"
p: "Pure1"
r: "Pure1 REST API"
m: "Monthly report"
a -> p -> r -> m
```
In **Pure1 Manage**, you see arrays, subscriptions and advice about renewals. For your own report, use the REST API.

## Make a Monthly Report

1. Register an application in Pure1: [Setup](../../pure1/deploy/index.md)
2. Install the client: `pip3 install py-pure-client`
3. Run the contract report every month: [Scripts](../operations/scripts.md)

## What the API Can Tell You

| You want | Path |
|---|---|
| End of support for each array | `/arrays/support-contracts` |
| Flex and other subscriptions | `/subscriptions`, `/subscription-licenses`, `/subscription-assets` |
| Advice about renewals | `/recommendations/support-contract-renewal` |

Commands for the array itself: [FlashArray](../../flasharray/operations/cli-reference.md), [FlashBlade](../../flashblade/operations/cli-reference.md).

## Verify

- Pure1 shows each array that has a contract. Compare it with your own list

Sources: [Evergreen Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html), Pure1 REST API 1.7. Your own contract counts first.

## See also

- [How It Works](how-it-works.md)
- [Design Standards](design-standards.md)
- [Guarantees](../standards/index.md)
