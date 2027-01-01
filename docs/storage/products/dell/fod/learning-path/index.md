---
tags:
  - dell
  - learning-path
description: "Dell Flex On Demand learning path: how it works, planning, monitoring usage and questions for Dell Financial Services."
---
# Dell Flex On Demand (FOD) — Learning Path

<div class="kb-summary">
Reading order for Dell Flex On Demand: what the payment model is, how to plan Committed and Buffer Capacity, and how to track usage on the array.

*Applies to: Dell Flex On Demand (Dell Financial Services)*
</div>

## Before you begin

<!-- b1-codfod -->
Facts on this page come from **Dell Financial Services' Flex On Demand flyer** (undated; it still uses the Dell EMC name). It's the only Dell document we have for Flex On Demand. Your contract with Dell Financial Services (DFS) is the authority for your own terms.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s1: "1. How it works"
n_s2: "2. Planning"
n_s3: "3. Tracking usage"
n_s4: "4. Questions and support"
n_s1 -> n_s2
n_s2 -> n_s3
n_s3 -> n_s4
```

## Stages

1. [How It Works](../architecture/how-it-works.md) — Committed and Buffer Capacity, and adding buffer
2. [Design Standards](../architecture/design-standards.md) — sizing and the terms to get in writing
3. [Health Checks](../operations/health-checks.md) — a monthly usage review on the array
4. [FAQ](../operations/faq.md) and [Escalation](../troubleshooting/escalation.md) — who to ask about what

Flex On Demand has no CLI of its own. To work with the equipment, use the array's section: [PowerMax](../../powermax/index.md), [PowerStore](../../powerstore/index.md) or [PowerScale](../../powerscale/index.md).

---

## See also

- [Fod — Procedures](../operations/procedures/)
- [Fod — Common Issues](../troubleshooting/common-issues/)
