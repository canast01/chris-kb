---
description: "Pure1 design standards: telemetry, access, API keys, notifications and VM Analytics."
tags:
  - architecture
  - pure

---
# Pure1 — Design Standards

<div class="kb-summary">
Pure1 design points: phone home enabled on every array, one Everpure IAM role per job, API access through registered applications with their own key pairs, alert notifications routed to a team, and VM Analytics where vCenter visibility is needed.

*Applies to: Everpure (formerly Pure Storage) Pure1 Manage, SaaS (public REST API 1.x, documented through 1.7)*
</div>

## Overview

<!-- b1-p1 -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com), the Everpure Certified Pure1 Professional exam objectives, the official Pure1 REST API 1.7 specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)) and Everpure's Python client ([py-pure-client](https://github.com/PureStorage-OpenConnect/py-pure-client)). Pure1 Manage screens change often; check the in-product help for your view. Nothing was run on a real system.

```mermaid
flowchart LR
    T["Phone home on"] --> I["IAM roles"] --> K["API keys"] --> N["Notifications"]
```

## Design Points

| Area | Standard |
|---|---|
| Telemetry | Phone home enabled on every array; without it Pure1 shows stale or no data |
| Access | Everpure IAM roles, least privilege per person |
| API | One registered application (key pair) per tool; private key kept encrypted |
| Alerts | Notification recipients set to a team mailbox, not one person |
| VMware | VM Analytics collector on the Everpure VMware appliance where VM views are needed |

## Verify

- Each array shows recent data, and API keys have an owner

---

## See also

- [Pure1 — How It Works](../how-it-works/)
- [Pure1 — Integrations](../integrations/)
- [Pure1 — Deploy](../../deploy/)
