---
description: "Evergreen//One common misunderstandings, corrected from the Product Guide and Terms of Use."
tags:
  - troubleshooting
  - evergreen-one
  - pure-storage
  - known-issues

---
# Evergreen//One — Known Issues

<div class="kb-summary">
Common Evergreen//One misunderstandings: thinking there's a burst tier, expecting monthly on-demand bills, giving only 30 days' notice, and counting thin-provisioned space as used capacity.

*Applies to: Everpure (formerly Pure Storage) Evergreen//One storage-as-a-service (Product Guide and Terms of Use as published in 2026)*
</div>

## Misunderstandings

<!-- b1-e1 -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen//One [Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html) and [Terms of Use](https://www.everpuredata.com/legal/evergreen-one-terms-of-use.html), Everpure's documentation at [support.everpuredata.com](https://support.everpuredata.com) and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence; terms change, so check the current guide. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_m: "Misunderstanding"
n_f: "Fact"
n_m -> n_f
```

- Earlier versions of this page counted thin provisioning toward billed capacity; billing uses
  Effective Used Capacity.

## Misunderstandings

| Belief | Fact |
|---|---|
| There's a burst tier | Use above the reserve is on-demand |
| On-demand is billed monthly | Each calendar quarter, in arrears |
| 30 days' notice is enough | 28 or 45 days, depending on the contract |
| Overdrive is covered by SLAs | SLA remedies don't apply during Overdrive |

---

## See also

- [Pure Storage FlashArray — Known Issues](../../flasharray/troubleshooting/known-issues.md)
- [Pure Storage FlashBlade — Known Issues](../../flashblade/troubleshooting/known-issues.md)
- [Pure1 — Known Issues](../../pure1/troubleshooting/known-issues.md)
