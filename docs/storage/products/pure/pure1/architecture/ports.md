---
description: "Pure1 network requirements: phone home and API access."
tags:
  - pure1
  - pure-storage
  - networking
  - firewall
  - ports
  - monitoring

---
# Pure1 — Ports and Network Requirements

<div class="kb-summary">
Pure1 needs outbound HTTPS from arrays (phone home) and from API clients to api.pure1.purestorage.com; the VM Analytics collector also needs access to vCenter and to Pure1. Get the full endpoint list from Everpure.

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
n_a: "Arrays"
n_p: "Pure1"
n_s: "Scripts"
n_api: "api.pure1.purestorage.com"
n_a -> n_p: "HTTPS out"
n_s -> n_api: "HTTPS"
```

## Requirements

| Flow | Requirement |
|---|---|
| Phone home | Outbound HTTPS from each array to Everpure (direct or through a proxy) |
| REST API | HTTPS to `api.pure1.purestorage.com` |
| VM Analytics | Collector reaches vCenter Servers and Pure1 |

Earlier versions of this page listed endpoints we couldn't confirm in a public Everpure document;
they've been removed. Ask Everpure for the current list for your firewall.

## Verify

- Arrays show recent data, and API calls connect

---

## See also

- [Pure1 — Architecture](../how-it-works/)
