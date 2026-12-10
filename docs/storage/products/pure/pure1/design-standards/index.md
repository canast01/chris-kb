---
description: "Pure1 configuration standards checklist."
tags:
  - pure

---
# Pure1 — Configuration Standards

<div class="kb-summary">
Pure1 configuration standards: phone home on every array, Everpure IAM roles by job, tags on arrays for ownership and environment, notifications to a team, and one API application per tool with an encrypted key.

*Applies to: Everpure (formerly Pure Storage) Pure1 Manage, SaaS (public REST API 1.x, documented through 1.7)*
</div>

## Overview

<!-- b1-p1 -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com), the Everpure Certified Pure1 Professional exam objectives, the official Pure1 REST API 1.7 specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)) and Everpure's Python client ([py-pure-client](https://github.com/PureStorage-OpenConnect/py-pure-client)). Pure1 Manage screens change often; check the in-product help for your view. Nothing was run on a real system.

```mermaid
flowchart LR
    P["Phone home"] --> R["IAM roles"] --> T["Array tags"] --> K["API apps"]
```

## Standards

| Item | Standard |
|---|---|
| Phone home | Enabled on every array |
| Access | Everpure IAM roles by job, reviewed each quarter |
| Tags | Array tags for owner, site and environment (`PUT /arrays/tags`) |
| Notifications | Team mailbox |
| API | One registered application per tool; private key encrypted (`openssl genrsa -aes256`) |

## Verify

- Each array has tags and recent data
