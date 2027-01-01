---
description: "Evergreen//One learning path."
tags:
  - learning-path
  - pure

---
# Evergreen//One — Learning Path

<div class="kb-summary">
Learning Evergreen//One: no Everpure exam is about it alone; a few objectives in other exams touch consumption models, entitlement and the cyber recovery SLA. Study the Product Guide, Terms of Use and these pages.

*Applies to: Everpure (formerly Pure Storage) Evergreen//One storage-as-a-service (Product Guide and Terms of Use as published in 2026)*
</div>

## Overview

<!-- b1-e1 -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen//One [Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html) and [Terms of Use](https://www.everpuredata.com/legal/evergreen-one-terms-of-use.html), Everpure's documentation at [support.everpuredata.com](https://support.everpuredata.com) and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence; terms change, so check the current guide. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_m: "Model"
n_t: "Tiers"
n_b: "Billing"
n_s: "SLAs"
n_m -> n_t
n_t -> n_b
n_b -> n_s
```

## Study Order

1. [How It Works](../architecture/how-it-works.md): reserve, on-demand, Effective Used Capacity, tiers.
2. [Lifecycle](../lifecycle/index.md): billing, notice periods, renewal.
3. [Standards](../standards/index.md): SLA list and conditions.
4. [API Reference](../cli-reference/index.md): reading usage.

## Exams That Touch It

Everpure's certification objectives mention Evergreen//One in a few places, such as consumption
models, configuring the entitlement, and the cyber recovery SLA. There's no Evergreen//One exam.

---

## See also

- [Evergreen One — Deploy](../../deploy/)
