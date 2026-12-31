---
tags:
  - operations
  - pure
description: "Everpure (Pure Storage) operations: alerts on FlashArray, FlashBlade and Pure1, support cases, and answers to common questions."
---
# Everpure Operations

<div class="kb-summary">
Alerts, support cases and common questions for all your systems.

*Applies to: Everpure (formerly Pure Storage) FlashArray, FlashBlade and Pure1*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="alerts/">
  <strong>Alerts</strong>
  <span>Where to look, on one system and for all.</span>
</a>

<a class="kb-card" href="pure1/">
  <strong>Pure1</strong>
  <span>Moved: this card leads to the new place.</span>
</a>

<a class="kb-card" href="support-cases/">
  <strong>Support Cases</strong>
  <span>Open a case, and what to send.</span>
</a>

<a class="kb-card" href="faq/">
  <strong>FAQ</strong>
  <span>Short answers.</span>
</a>

</div>

## When an alert arrives

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Alert"
q: "Can the servers\nstill read and write?"
n: "Open a case with the\nhighest priority"
y: "Read the alert on the\nsystem or in Pure1"
a -> q
q -> n: "no"
q -> y: "yes"
```

Daily tasks for one product are on its own page: [FlashArray](../flasharray/index.md), [FlashBlade](../flashblade/index.md) and [Pure1](../pure1/index.md).
