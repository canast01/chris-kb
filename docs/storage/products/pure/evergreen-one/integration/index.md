---
description: "Evergreen//One integration steps."
tags:
  - pure

---
# Evergreen//One — Integration Guide

<div class="kb-summary">
Onboarding Evergreen//One into your tools: get Pure1 access and an API application, enable Everpure Edge Services on the arrays, then read subscription and license data through the Pure1 API.

*Applies to: Everpure (formerly Pure Storage) Evergreen//One storage-as-a-service (Product Guide and Terms of Use as published in 2026)*
</div>

## Steps

<!-- b1-e1 -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen//One [Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html) and [Terms of Use](https://www.everpuredata.com/legal/evergreen-one-terms-of-use.html), Everpure's documentation at [support.everpuredata.com](https://support.everpuredata.com) and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence; terms change, so check the current guide. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_p: "Pure1 access"
n_e: "Edge Services"
n_api: "API application"
n_p -> n_e
n_e -> n_api
```

## Steps

1. Get Pure1 access for the people who manage the subscription.
2. Make sure Everpure Edge Services and the required agents are on for every array in the license.
3. Register a Pure1 API application ([Pure1 setup](../../pure1/deploy/index.md)).
4. Read license data ([API Reference](../cli-reference/index.md)).
