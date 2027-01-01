---
tags:
  - architecture
  - dell
description: "Flex On Demand architecture: Committed and Buffer Capacity, all installed on day one, with usage measured by automated tools installed with the equipment (Dell Financial Services' flyer)."
---
# Flex on Demand — Architecture

<div class="kb-summary">
Flex On Demand architecture: Committed and Buffer Capacity, all installed on day one, with usage measured by automated tools installed with the equipment (Dell Financial Services' flyer).

*Applies to: Dell Flex On Demand (Dell Financial Services)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>How it works, integrations, and design standards.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>The usage-measurement tooling and what to ask Dell.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Sizing Committed and Buffer Capacity, and the terms to get in writing.</span></a>
</div>

## Overview

From Dell Financial Services' Flex On Demand flyer:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Committed Capacity\nfixed payment"
n_c: "All equipment\ninstalled on day one"
n_b: "Buffer Capacity\npay for what you use"
n_d: "Usage measured by tools\ninstalled with the equipment"
n_a -> n_c
n_b -> n_c
n_c -> n_d
```

See [How It Works](how-it-works.md) for details.
