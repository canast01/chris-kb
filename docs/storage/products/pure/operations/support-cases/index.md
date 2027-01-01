---
description: "Everpure support cases."
tags:
  - operations
  - pure

---
# Everpure Storage — Support Cases

<div class="kb-summary">
Opening an Everpure support case: check that phone home works, collect alerts and diagnostics from the product pages, open the case in Pure1 Manage Support Center, and allow remote assist if Everpure asks.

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
n_d: "Diagnostics"
n_c: "Pure1 Support Center"
n_r: "Remote assist\nif asked"
n_d -> n_c
n_c -> n_r
```

- Earlier versions of this page used a `purecli` CLI and FlashBlade commands that don't exist.

## Steps

1. Collect details: [FlashArray Diagnostics](../../flasharray/troubleshooting/diagnostics.md) or
   [FlashBlade Diagnostics](../../flashblade/troubleshooting/diagnostics.md).
2. Open the case in Pure1 Manage Support Center with the array name, version, timeline and alerts.
3. Allow remote assist if Everpure asks ([FlashArray Escalation](../../flasharray/troubleshooting/escalation.md),
   [FlashBlade Escalation](../../flashblade/troubleshooting/escalation.md)).

## Verify

- The case has the array, version, timeline and alerts

---

## See also

- [Pure Storage — Alerts](../alerts/)
- [Pure Storage — Pure1](../pure1/)
- [Pure Storage — Overview](../../)
