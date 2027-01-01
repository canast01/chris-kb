---
tags:
  - architecture
  - dell
description: "Capacity on Demand architecture: no Dell document we have describes it. See the array's own pages and Flex On Demand."
---
# Capacity on Demand — Architecture

<div class="kb-summary">
Capacity on Demand architecture: no Dell document we have describes it. See the array's own pages and Flex On Demand.

*Applies to: Dell Capacity on Demand (no checked Dell source)*
</div>

![Capacity on Demand Architecture](../../../../../assets/cod-architecture-overview.svg)

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>How it works, integrations, and design standards.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>What is and isn't documented about COD integrations.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Sizing from array figures, and getting terms in writing.</span></a>
</div>

## Overview

No Dell document we have describes Capacity on Demand. Earlier versions of this page described capacity states and
license activation that we couldn't check, so they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Question about COD"
n_b: "Your agreement and\nDell account team"
n_c: "Array capacity:\nthe array's own pages"
n_a -> n_b
n_a -> n_c
```
