---
tags:
  - architecture
  - dell
description: "How Dell Flex On Demand works: Committed Capacity, Buffer Capacity, usage measurement and adding buffer, from Dell Financial Services' flyer."
---
# Flex on Demand — How It Works

<div class="kb-summary">
How Dell Flex On Demand works: a Dell Financial Services payment model with a fixed Committed Capacity payment and a variable payment for the Buffer Capacity you use, with all equipment installed on day one.

*Applies to: Dell Flex On Demand (Dell Financial Services)*
</div>

## Overview

<!-- b1-codfod -->
Facts on this page come from **Dell Financial Services' Flex On Demand flyer** (undated; it still uses the Dell EMC name). It's the only Dell document we have for Flex On Demand. Your contract with Dell Financial Services (DFS) is the authority for your own terms.

Flex On Demand is a **payment model from Dell Financial Services**, not a product feature you configure. According to
the flyer, it's offered on Dell storage, Intel-based PowerEdge servers, selected HCI solutions and (when the flyer was
written) PowerOne converged infrastructure.

## How It Works

The flyer describes three steps:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "1. Project and select\nAgree Committed and\nBuffer Capacity"
n_b: "2. Use it\nEverything installed\non day one"
n_c: "3. Flex\nUsage keeps near the top?\nOption to add buffer"
n_a -> n_b
n_b -> n_c
```

| Term | Meaning (from the flyer) |
|---|---|
| Committed Capacity | The capacity you need now; a **fixed** part of each payment, whatever you use |
| Buffer Capacity | Extra capacity installed for future needs; you pay a **variable** amount for what you use |
| Usage measurement | Buffer usage is measured regularly by automated tools installed with the equipment |
| Adding buffer | If usage consistently takes most of the buffer, you can have more buffer installed; your Committed Capacity and its payment then increase |

## What the Flyer Doesn't Say

The flyer doesn't describe how usage is calculated (for example averages or peaks), the billing period, which tools
measure usage, or what happens at the end of the term. Get these from your DFS agreement or account manager.

---

## See also

- [Fod — Design Standards](../design-standards/)
- [Fod — Integrations](../integrations/)
