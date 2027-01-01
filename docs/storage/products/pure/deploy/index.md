---
description: "Pointers to Everpure deployment pages."
tags:
  - deployment
  - pure
search:
  boost: 1.5
---
# Everpure Storage — Getting Started

<div class="kb-summary">
Getting started with Everpure storage: deployment steps are on each product's page (FlashArray, FlashBlade), and Pure1 setup is in the Pure1 section.

*Applies to: Everpure (formerly Pure Storage) FlashArray, FlashBlade and Pure1*
</div>

## Before you begin

<!-- b1-ps -->
These shared pages point to the product sections, which were rewritten from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official REST API specifications. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_fa: "FlashArray deploy"
n_p: "Pure1 setup"
n_fb: "FlashBlade deploy"
n_fa -> n_p
n_fb -> n_p
```

- Earlier versions of this page repeated deployment steps that are now on the product pages,
  checked against Everpure's documentation.

## Where to Go

| Task | Page |
|---|---|
| FlashArray deployment | [FlashArray Deploy](../flasharray/deploy/index.md) |
| FlashBlade deployment | [FlashBlade Deploy](../flashblade/deploy/index.md) |
| Pure1 setup and API access | [Pure1 Initial Setup](../pure1/deploy/index.md) |

## Verify

- Each product page's checks pass

---

## See also

- [Evergreen](../evergreen/)
- [Evergreen One](../evergreen-one/)
- [Flasharray](../flasharray/)
- [Flashblade](../flashblade/)
- [Operations](../operations/)
- [Pure1](../pure1/)
- [Pure Storage — Overview](../)
