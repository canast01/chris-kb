---
tags:
  - architecture
  - dell
description: "Dell Capacity on Demand how it works: no checked Dell source; use the array's pages, Flex On Demand and your Dell agreement."
---
# Capacity on Demand — How It Works

<div class="kb-summary">
Capacity on Demand how it works: no Dell document we have describes COD, so this page points to the array's own checked pages, Flex On Demand and your Dell agreement.

*Applies to: Dell Capacity on Demand (no checked Dell source)*
</div>

![Capacity on Demand — How It Works](../../../../../assets/storage-dell-cod-architecture-how-it-works.svg)

## Before you begin

<!-- b1-codfod -->
We have **no Dell document** that describes Capacity on Demand, and the Solutions Enabler and Unisphere guides we checked don't mention it. Earlier versions of this section described three different things under the COD name (capacity licensing on PowerMax, an S3 object store and a desktop service); none matched a Dell document, so that content has been removed. Confirm anything about COD with your Dell account team.

## What You Can Rely On

How Capacity on Demand works isn't described in any Dell document we have, so this page doesn't describe it.

| Need | Where |
|---|---|
| Capacity on the array (used, free, installed) | The array's own section, such as [PowerMax](../../powermax/index.md) |
| A Dell pay-as-you-use model we have a document for | [Flex On Demand](../../fod/architecture/how-it-works.md) (Dell Financial Services) |
| The terms of any capacity agreement you have | Your contract and your Dell account team |

```mermaid
flowchart LR
    A["Question about COD"] --> B["Your contract and Dell account team"]
    A --> C["Array capacity: the array's own tools"]
```

---

## See also

- [Cod — Design Standards](../design-standards/)
- [Cod — Integrations](../integrations/)
