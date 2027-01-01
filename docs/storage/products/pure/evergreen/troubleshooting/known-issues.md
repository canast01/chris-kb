---
description: "Evergreen misunderstandings corrected from Everpure's program terms."
tags:
  - troubleshooting
  - evergreen
  - pure-storage
  - known-issues

---
# Evergreen — Known Issues

<div class="kb-summary">
Common Evergreen misunderstandings: that it's a lease, that Flex is a lease, that new controllers come automatically without renewing, and that it covers FlashArray only.

*Applies to: Everpure (formerly Pure Storage) Evergreen//Forever, Evergreen//Foundation and Evergreen//Flex subscriptions (program terms as published in 2026)*
</div>

## Misunderstandings

<!-- b1-eg -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen pages: the [Evergreen Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html), the [Evergreen//Forever subscription page](https://www.everpuredata.com/products/evergreen-staas/forever/subscriptions.html), Everpure's Evergreen//Flex FAQ, and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_m: "Belief"
n_f: "Fact"
n_m -> n_f
```

## Misunderstandings

| Belief | Fact |
|---|---|
| Evergreen is a lease | You own Forever, Foundation and Flex hardware |
| Controllers are replaced automatically | Ever Modern comes with a 3-year renewal (6 years for //E) |
| FlashArray only | Covers FlashArray and FlashBlade |
| Flex is for FlashBlade blade swaps | Flex is usage-based pricing on owned hardware |

Source: [Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html).

---

## See also

- [Pure Storage FlashArray — Known Issues](../../flasharray/troubleshooting/known-issues.md)
- [Pure Storage FlashBlade — Known Issues](../../flashblade/troubleshooting/known-issues.md)
- [Pure1 — Known Issues](../../pure1/troubleshooting/known-issues.md)
