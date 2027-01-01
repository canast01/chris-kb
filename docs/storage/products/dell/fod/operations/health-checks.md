---
tags:
  - dell
  - operations
description: "Dell Flex On Demand monthly check: Buffer Capacity usage from the array's figures, compared with what Dell Financial Services bills."
---
# FOD — Health Checks

<div class="kb-summary">
A monthly Flex On Demand usage review: read used capacity on the array, work out how much Buffer Capacity you're using, and compare it with the DFS bill.

*Applies to: Dell Flex On Demand (Dell Financial Services)*
</div>

## Before you begin

<!-- b1-codfod -->
Facts on this page come from **Dell Financial Services' Flex On Demand flyer** (undated; it still uses the Dell EMC name). It's the only Dell document we have for Flex On Demand. Your contract with Dell Financial Services (DFS) is the authority for your own terms.

## Run This Routine

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Read used capacity\non the array"
n_b: "Buffer in use =\nused minus Committed"
n_c: "Compare with\nthe DFS bill"
n_a -> n_b
n_b -> n_c
```

Once a month, before the bill arrives:

1. Read **used capacity** from the array's own reports ([PowerMax](../../powermax/index.md), [PowerStore](../../powerstore/index.md) or [PowerScale](../../powerscale/index.md)).
2. Work out how much of the **Buffer Capacity** you're using (your Committed and Buffer figures are in the agreement).
3. Compare it with what DFS bills, and raise differences with your account manager.

Example, using your own figures in TB:

```bash
committed_tb=100; buffer_tb=50; used_tb=120
echo "Buffer in use: $(( used_tb > committed_tb ? used_tb - committed_tb : 0 )) TB of ${buffer_tb} TB ($(( (used_tb > committed_tb ? used_tb - committed_tb : 0) * 100 / buffer_tb ))%)"
```

```text
Buffer in use: 20 TB of 50 TB (40%)
```

If you're consistently using most of the buffer, the flyer says you can ask for more; that also raises the Committed
Capacity and its payment.

---

## See also

- [Fod — Procedures](../procedures/)
- [Fod — CLI Reference](../cli-reference/)
- [Fod — Common Issues](../../troubleshooting/common-issues/)
