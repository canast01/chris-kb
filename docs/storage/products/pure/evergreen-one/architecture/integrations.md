---
tags:
  - architecture
  - pure
description: "Connect Evergreen//One: Pure1 access, Everpure Edge Services on the arrays, and the Pure1 REST API for usage, licenses and invoices."
---
# Evergreen//One — Integrations

<div class="kb-summary">
Get usage, licenses and invoices into your own tools.

*Applies to: Everpure (formerly Pure Storage) Evergreen//One*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Arrays with\nEdge Services"
p: "Pure1"
u: "People: usage,\nSLA, invoices"
r: "REST API:\nyour reports"
a -> p
p -> u
p -> r
```
!!! warning "Keep Edge Services switched on"
    The guarantees (SLAs) depend on it. If it's off, you can lose the right to a credit.

## Set It Up

1. Give Pure1 access to the people who look after the subscription
2. Check that Everpure Edge Services and the needed agents run on **every** array of the license
3. Register an application in Pure1: [Setup](../../pure1/deploy/index.md)
4. Read the license data: [API Reference](../cli-reference/index.md)

## What You Get

| What | Use |
|---|---|
| Pure1 Manage | usage, SLA reports, invoices |
| REST API 1.7 | `/subscriptions`, `/subscription-licenses`, `/subscription-assets`, `/invoices` |
| Workload Planner | growth. The 25% buffer covers only growth that you **planned** |

## Verify

- The usage in Pure1 is about what you expect. Compare it with the invoice

Sources: [Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html), [Terms of Use](https://www.everpuredata.com/legal/evergreen-one-terms-of-use.html). Your own contract counts first.

## See also

- [How It Works](how-it-works.md)
- [Design Standards](design-standards.md)
- [Standards and SLAs](../standards/index.md)
