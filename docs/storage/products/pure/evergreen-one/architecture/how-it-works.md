---
description: "Evergreen//One service model: tiers, reserve commitment, on-demand, Effective Used Capacity and SLAs, from Everpure's Product Guide and Terms of Use."
tags:
  - architecture
  - pure

---
# Evergreen//One — How It Works

<div class="kb-summary">
How Evergreen//One works: Everpure owns and runs the storage in your site; you subscribe to a service tier, commit to a reserve amount billed in advance, and pay for on-demand use above it in arrears, with guaranteed performance and SLAs measured per license.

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
n_t: "Service tier"
n_r: "Reserve commitment\n(billed in advance)"
n_o: "On-demand\n(billed in arrears)"
n_s: "SLAs per license"
n_t -> n_r
n_r -> n_o
n_t -> n_s
```

- Earlier versions of this page described "reserved, burst and performance tiers" defined in a
  service agreement. Evergreen//One has fixed catalog tiers, a reserve commitment and on-demand use.

## The Model

| Term | Meaning |
|---|---|
| License | A subscription service at one site; SLAs are measured per license |
| Reserve Commitment | Capacity you commit to, billed in advance (monthly, quarterly or yearly) |
| On-demand | Use above the reserve, billed each calendar quarter in arrears on average daily use |
| Effective Used Capacity | The capacity measured for billing and guaranteed performance |
| Guaranteed performance | The greater of (tier density x the higher of reserve or Effective Used Capacity) or the tier floor |
| Target performance ceiling | Up to 25% above guaranteed performance |
| Overdrive | Performance above the ceiling; SLA remedies don't apply while it's in use |

## Tiers

| Service | Guaranteed performance per TiB | Floor | Latency goal |
|---|---|---|---|
| UBF Performance | 8 MB/s or 500 IOPS | 2 GB/s or 125,000 IOPS | under 1 ms |
| UBF Premium | 24 MB/s or 1,500 IOPS | 4 GB/s or 250,000 IOPS | under 1 ms |
| UBF Ultra | 48 MB/s or 3,000 IOPS | 6 GB/s or 375,000 IOPS | under 1 ms |
| UBF Capacity | 1.6 MB/s or 100 IOPS | 1 GB/s or 62,500 IOPS | under 5 ms |
| UBF Adaptive | Set by the throughput you provision | | under 5 ms |
| UFFO Standard | 10 MB/s | 3 GB/s | |
| UFFO Performance | 20 MB/s | 6 GB/s | |
| UFFO Premium | 50 MB/s | 10 GB/s | |
| UFFO Adaptive | Set by the throughput you provision | | |
| UDR B&F | 0.5 MB/s | | under 15 ms |
| UDR F&O | 1 MB/s | | |

Source: [Evergreen//One Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html). UBF figures assume a 70:30 read/write mix. Cloud Block
Store and Evergreen//One for AI vary with the configuration you choose.

## Verify

- You can name your tier, reserve and current use

---

## See also

- [Evergreen//One — Design Standards](../design-standards/)
- [Evergreen//One — Integrations](../integrations/)
