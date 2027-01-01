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

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_p: "Phone home"
n_r: "IAM roles"
n_t: "Array tags"
n_k: "API apps"
n_p -> n_r
n_r -> n_t
n_t -> n_k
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
