---
description: "Pure1 integrations: REST API, Python client, Postman, VM Analytics, OpenTelemetry and Workflow Orchestration."
tags:
  - architecture
  - pure

---
# Pure1 — Integrations

<div class="kb-summary">
Pure1 integrations: the REST API 1.x and Everpure's Python client, the Postman collection, VM Analytics for vCenter, OpenTelemetry for SIEM and monitoring tools, and Workflow Orchestration for automation.

*Applies to: Everpure (formerly Pure Storage) Pure1 Manage, SaaS (public REST API 1.x, documented through 1.7)*
</div>

## Overview

<!-- b1-p1 -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com), the Everpure Certified Pure1 Professional exam objectives, the official Pure1 REST API 1.7 specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)) and Everpure's Python client ([py-pure-client](https://github.com/PureStorage-OpenConnect/py-pure-client)). Pure1 Manage screens change often; check the in-product help for your view. Nothing was run on a real system.

```mermaid
flowchart LR
    P["Pure1"] --> A["REST API,<br/>py-pure-client"]
    P --> O["OpenTelemetry,<br/>SIEM"]
    P --> W["Workflow<br/>Orchestration"]
```

## Integrations

| Integration | Notes |
|---|---|
| REST API 1.x | OAuth 2.0 token exchange with a signed JWT ([spec](https://github.com/PureStorage-OpenConnect/swagger)) |
| Python | `py-pure-client`, module `pypureclient.pure1` |
| Postman | Everpure's Pure1 REST API collection ([setup guide](https://support.everpuredata.com/r/pure1-manage-rest-api/pure1-rest-api-postman-collection-setup-guide)) |
| VM Analytics | Collector needs vCenter read-only access and phone home |
| OpenTelemetry | Sends Pure1 data to SIEM and monitoring tools |
| Workflow Orchestration | Triggers and actions for recurring storage tasks |

## Verify

- Each integration authenticates with its own identity

---

## See also

- [Pure1 — How It Works](../how-it-works/)
- [Pure1 — Design Standards](../design-standards/)
