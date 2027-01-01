---
tags:
  - dell
  - operations
description: "Dell Capacity on Demand health checks: no checked Dell source; use the array's pages, Flex On Demand and your Dell agreement."
---
# COD — Health Checks

<div class="kb-summary">
Capacity on Demand health checks: no Dell document we have describes COD, so this page points to the array's own checked pages, Flex On Demand and your Dell agreement.

*Applies to: Dell Capacity on Demand (no checked Dell source)*
</div>

## Before you begin

<!-- b1-codfod -->
We have **no Dell document** that describes Capacity on Demand, and the Solutions Enabler and Unisphere guides we checked don't mention it. Earlier versions of this section described three different things under the COD name (capacity licensing on PowerMax, an S3 object store and a desktop service); none matched a Dell document, so that content has been removed. Confirm anything about COD with your Dell account team.

## What You Can Rely On

Check capacity with the array's own health checks.

| Need | Where |
|---|---|
| Capacity on the array (used, free, installed) | The array's own section, such as [PowerMax](../../powermax/index.md) |
| A Dell pay-as-you-use model we have a document for | [Flex On Demand](../../fod/architecture/how-it-works.md) (Dell Financial Services) |
| The terms of any capacity agreement you have | Your contract and your Dell account team |

## Run This Routine

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Read installed and used\ncapacity on the array"
n_b: "Work out % used"
n_c: "Compare with\nyour agreement"
n_a -> n_b
n_b -> n_c
```

Monthly: read installed and used capacity from the array's own reports, work out the percentage used, and
compare it with what your agreement says you have.

```bash
installed_tb=150; used_tb=120
echo "Used: $(( used_tb * 100 / installed_tb ))% of installed capacity"
```

```text
Used: 80% of installed capacity
```

---

## See also

- [Cod — Procedures](../procedures/)
- [Cod — CLI Reference](../cli-reference/)
- [Cod — Common Issues](../../troubleshooting/common-issues/)
