---
description: "Evergreen//One security points."
tags:
  - pure
  - security

---
# Evergreen//One — Security

<div class="kb-summary">
Security for Evergreen//One: data stays on Everpure-owned systems in your site under your control; Everpure needs telemetry through Edge Services; access to subscription data is through Pure1 roles and API applications; the cyber recovery and resilience SLA is an add-on.

*Applies to: Everpure (formerly Pure Storage) Evergreen//One storage-as-a-service (Product Guide and Terms of Use as published in 2026)*
</div>

## Before you begin

<!-- b1-e1 -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen//One [Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html) and [Terms of Use](https://www.everpuredata.com/legal/evergreen-one-terms-of-use.html), Everpure's documentation at [support.everpuredata.com](https://support.everpuredata.com) and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence; terms change, so check the current guide. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_d: "Your data,\nyour site"
n_e: "Edge Services\ntelemetry"
n_p: "Pure1 access"
n_d -> n_e
n_e -> n_p
```

## Points

| Area | Detail |
|---|---|
| Data | On systems in your site; array security is covered on the [FlashArray](../../flasharray/security/index.md) and [FlashBlade](../../flashblade/security/index.md) pages |
| Telemetry | Edge Services and agents are required for the SLAs |
| Access | Pure1 roles for people; Pure1 API applications for tools |
| Cyber recovery | An add-on SLA in the [Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html) |
| Data loss | Zero Data Loss SLA: Everpure first offers data recovery services |

Earlier versions of this page described controls we couldn't verify; they've been removed.

## Verify

- Access to subscription data is limited to the right people
