---
description: "Evergreen//One FAQ from the Product Guide and Terms of Use."
tags:
  - pure-evergreen-one
  - faq
  - operations

---
# Evergreen//One — FAQ

<div class="kb-summary">
Answers to common Evergreen//One questions: who owns the hardware, how billing works, what happens above the reserve, how much notice growth needs, and where to see usage.

*Applies to: Everpure (formerly Pure Storage) Evergreen//One storage-as-a-service (Product Guide and Terms of Use as published in 2026)*
</div>

## Answers

<!-- b1-e1 -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen//One [Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html) and [Terms of Use](https://www.everpuredata.com/legal/evergreen-one-terms-of-use.html), Everpure's documentation at [support.everpuredata.com](https://support.everpuredata.com) and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence; terms change, so check the current guide. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_q: "Question"
n_f: "This FAQ"
n_q -> n_f
```

## Answers

### What happens when use goes above the reserve?

It's billed as on-demand use, each calendar quarter in arrears.

### Is there a burst tier?

No. Use above the reserve is on-demand. Overdrive is performance above the target ceiling, and SLA
remedies don't apply while it's in use.

### How much notice does growth need?

Forecast growth is covered by a 25% buffer up to 1 PiB. Larger unforecast growth needs 28 or 45 days'
notice.

### Where do I see usage?

Pure1 Manage, or `/subscription-licenses` in the Pure1 API.

### What availability is guaranteed?

99.9999%, with service credits from 3% to 100% as downtime grows ([Standards](../standards/index.md)).
