---
tags:
  - dell
  - learning-path
description: "Dell Capacity on Demand learning path: no checked Dell source; use the array's pages, Flex On Demand and your Dell agreement."
---
# Dell Capacity on Demand (COD) — Learning Path

<div class="kb-summary">
Capacity on Demand learning path: no Dell document we have describes COD, so this page points to the array's own checked pages, Flex On Demand and your Dell agreement.

*Applies to: Dell Capacity on Demand (no checked Dell source)*
</div>

## Before you begin

<!-- b1-codfod -->
We have **no Dell document** that describes Capacity on Demand, and the Solutions Enabler and Unisphere guides we checked don't mention it. Earlier versions of this section described three different things under the COD name (capacity licensing on PowerMax, an S3 object store and a desktop service); none matched a Dell document, so that content has been removed. Confirm anything about COD with your Dell account team.

## What You Can Rely On

There's nothing COD-specific to learn from a checked source. Start with the array's section and with Flex On Demand.

| Need | Where |
|---|---|
| Capacity on the array (used, free, installed) | The array's own section, such as [PowerMax](../../powermax/index.md) |
| A Dell pay-as-you-use model we have a document for | [Flex On Demand](../../fod/architecture/how-it-works.md) (Dell Financial Services) |
| The terms of any capacity agreement you have | Your contract and your Dell account team |

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s1: "Array capacity basics"
n_s2: "Flex On Demand"
n_s3: "Your agreement"
n_s1 -> n_s2
n_s2 -> n_s3
```

---

## See also

- [Cod — Procedures](../operations/procedures/)
- [Cod — Common Issues](../troubleshooting/common-issues/)
