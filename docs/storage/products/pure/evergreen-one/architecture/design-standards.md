---
description: "Evergreen//One design standards from the Product Guide's SLA conditions."
tags:
  - architecture
  - pure

---
# Evergreen//One — Design Standards

<div class="kb-summary">
Designing for Evergreen//One: pick the tier from the workload's performance per TiB, size the reserve from the forecast, keep Everpure Edge Services and agents on, keep systems at 80% or more utilized and current on upgrades, and provide 200-240 V power and rack space for growth.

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
n_w: "Workload"
n_t: "Tier"
n_r: "Reserve size"
n_c: "SLA conditions"
n_w -> n_t
n_t -> n_r
n_r -> n_c
```

## SLA Conditions to Design For

The Product Guide's SLAs depend on these conditions:

| Condition | Design rule |
|---|---|
| Telemetry | Everpure Edge Services and all required agents enabled |
| Upgrades | Systems kept current under the Evergreen//One Upgrade Policy |
| Utilization | Workloads balanced across the license's systems, each at 80% or more |
| Power and space | High-line AC (200-240 V) and rack space for expansion |

## Sizing

| Decision | Rule |
|---|---|
| Tier | Match the workload's needed MB/s or IOPS per TiB to the tier table ([How It Works](how-it-works.md)) |
| Reserve | Your forecast; use above it is billed on demand |
| Growth | 25% buffer for forecast growth, up to 1 PiB; larger unforecast growth needs 28 or 45 days' notice |

Source: [Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html).

## Verify

- The design meets every SLA condition

---

## See also

- [Evergreen//One — How It Works](../how-it-works/)
- [Evergreen//One — Integrations](../integrations/)
