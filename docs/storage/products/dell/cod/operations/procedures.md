---
tags:
  - dell
  - operations
description: "Dell Capacity on Demand procedures: no checked Dell source; use the array's pages, Flex On Demand and your Dell agreement."
---
# COD — Procedures

<div class="kb-summary">
Capacity on Demand procedures: no Dell document we have describes COD, so this page points to the array's own checked pages, Flex On Demand and your Dell agreement.

*Applies to: Dell Capacity on Demand (no checked Dell source)*
</div>

## Before you begin

<!-- b1-codfod -->
We have **no Dell document** that describes Capacity on Demand, and the Solutions Enabler and Unisphere guides we checked don't mention it. Earlier versions of this section described three different things under the COD name (capacity licensing on PowerMax, an S3 object store and a desktop service); none matched a Dell document, so that content has been removed. Confirm anything about COD with your Dell account team.

## What You Can Rely On

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Capacity change needed"
n_b: "Dell account team"
n_c: "Terms in writing"
n_d: "Check the array\nreports the capacity"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

There are no documented COD procedures. Changes to capacity agreements go through your Dell account team.

| Need | Where |
|---|---|
| Capacity on the array (used, free, installed) | The array's own section, such as [PowerMax](../../powermax/index.md) |
| A Dell pay-as-you-use model we have a document for | [Flex On Demand](../../fod/architecture/how-it-works.md) (Dell Financial Services) |
| The terms of any capacity agreement you have | Your contract and your Dell account team |

## Verify

- Your agreement states the capacity you have and how it is billed
- The array reports the installed capacity the agreement describes

---

## See also

- [Cod — Health Checks](../health-checks/)
- [Cod — CLI Reference](../cli-reference/)
- [Cod — Common Issues](../../troubleshooting/common-issues/)
