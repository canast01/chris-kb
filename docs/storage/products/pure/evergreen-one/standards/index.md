---
description: "Evergreen//One standards: the SLA list and availability credits."
tags:
  - pure

---
# Evergreen//One — Standards and SLAs

<div class="kb-summary">
Evergreen//One SLAs in the Product Guide: guaranteed performance, 99.9999% availability with credits from 3% to 100%, buffer capacity, energy efficiency, zero planned downtime, no data migration and zero data loss, plus Paid Power & Rack and add-ons such as cyber recovery and site rebalance.

*Applies to: Everpure (formerly Pure Storage) Evergreen//One storage-as-a-service (Product Guide and Terms of Use as published in 2026)*
</div>

## SLAs

<!-- b1-e1 -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen//One [Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html) and [Terms of Use](https://www.everpuredata.com/legal/evergreen-one-terms-of-use.html), Everpure's documentation at [support.everpuredata.com](https://support.everpuredata.com) and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence; terms change, so check the current guide. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "SLAs"
n_c: "Conditions met?"
n_r: "Credit if missed"
n_s -> n_c
n_c -> n_r
```

- Earlier versions of these pages listed only three SLAs.

## SLAs

| SLA | Summary |
|---|---|
| Performance | Guaranteed performance by tier ([How It Works](../architecture/how-it-works.md)) |
| Availability | 99.9999% |
| Buffer capacity | 25% for forecast growth, up to 1 PiB |
| Energy efficiency | Maximum watts per TiB by tier (for example UBF Performance 3 W/TiB) |
| Zero planned downtime | Upgrades without planned outages |
| No data migration | Upgrades without migrating data; credit up to 12 months |
| Zero data loss | Data recovery services first, then remedies |
| Paid Power & Rack | Everpure pays for the power and rack space the reserve uses (minimum reserve applies) |
| Add-ons | Cyber recovery and resilience, site rebalance |

## Availability Credits

| Availability | Downtime per month above | Credit |
|---|---|---|
| 99.9999% | 2.6 seconds | 3% |
| 99.999% | 26 seconds | 5% |
| 99.99% | 4.4 minutes | 10% |
| 99.95% | 21.9 minutes | 25% |
| 99.9% | 43.8 minutes | 100% |

SLAs depend on conditions such as Edge Services being on and systems at 80% or more
([Design Standards](../architecture/design-standards.md)). Source: [Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html).
