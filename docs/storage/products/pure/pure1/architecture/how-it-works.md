---
description: "Pure1 architecture: telemetry, Pure1 Manage views, assessments and the REST API, from Everpure's public documentation."
tags:
  - architecture
  - pure

---
# Pure1 — How It Works

<div class="kb-summary">
How Pure1 works: arrays and Everpure appliances phone home telemetry to Everpure's cloud, where Pure1 Manage shows fleet health, capacity, performance, protection, security assessments and subscriptions, and exposes a read-mostly REST API 1.x.

*Applies to: Everpure (formerly Pure Storage) Pure1 Manage, SaaS (public REST API 1.x, documented through 1.7)*
</div>

## Overview

<!-- b1-p1 -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com), the Everpure Certified Pure1 Professional exam objectives, the official Pure1 REST API 1.7 specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)) and Everpure's Python client ([py-pure-client](https://github.com/PureStorage-OpenConnect/py-pure-client)). Pure1 Manage screens change often; check the in-product help for your view. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Arrays,\nappliances"
n_p: "Pure1 cloud"
n_m: "Pure1 Manage,\nmobile app"
n_api: "REST API 1.x"
n_a -> n_p: "phone home"
n_p -> n_m
n_p -> n_api
```

## How It Fits Together

| Part | What it does |
|---|---|
| Telemetry | Arrays send logs and metrics to Everpure (phone home); Pure1 has no on-premises install |
| Pure1 Manage | Web views for fleet, alerts, capacity, performance, protection, assessments, subscriptions, planning |
| Mobile app | Pure1 Manage on a phone |
| REST API 1.x | Read access to the same data, plus array tags and planning simulations ([spec](https://github.com/PureStorage-OpenConnect/swagger)) |
| VM Analytics | A collector on the Everpure VMware appliance sends vCenter data to Pure1 |

Earlier versions of this page described a v2 Pure1 API; the public spec is a single 1.x line (1.0 to 1.7).

## Verify

- Your arrays appear in Pure1 Manage with recent data

---

## See also

- [Pure1 — Design Standards](../design-standards/)
- [Pure1 — Integrations](../integrations/)
- [Pure1 — Deploy](../../deploy/)
