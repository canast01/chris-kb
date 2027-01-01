---
description: "Evergreen//One network requirements."
tags:
  - evergreen-one
  - pure-storage
  - networking
  - firewall
  - ports
  - storage-as-a-service

---
# Evergreen//One — Ports and Network Requirements

<div class="kb-summary">
Evergreen//One network needs: arrays must reach Everpure for telemetry and Edge Services (outbound HTTPS, direct or by proxy), and API clients reach api.pure1.purestorage.com. Get the full endpoint list from Everpure.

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
n_a: "Arrays"
n_e: "Everpure,\nEdge Services"
n_a -> n_e: "HTTPS out"
```

## Requirements

| Flow | Requirement |
|---|---|
| Telemetry and Edge Services | Outbound HTTPS from each array, direct or by proxy |
| Pure1 API | HTTPS to `api.pure1.purestorage.com` |

The SLAs require Edge Services and agents to be on, so blocked telemetry can affect them. Earlier
versions of this page listed ports we couldn't verify; ask Everpure for the current list.

## Verify

- Pure1 shows recent data for every array in the license

---

## See also

- [Pure Storage Evergreen//One — Architecture](../how-it-works/)
