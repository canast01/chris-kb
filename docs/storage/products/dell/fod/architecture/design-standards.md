---
tags:
  - architecture
  - dell
description: "Dell Flex On Demand planning: sizing Committed and Buffer Capacity, the terms to get in writing, and monitoring usage on the array."
---
# FOD — Standards

<div class="kb-summary">
Planning guidance for Dell Flex On Demand: agree Committed and Buffer Capacity with Dell Financial Services, size from real usage data, and get the measurement terms in writing.

*Applies to: Dell Flex On Demand (Dell Financial Services)*
</div>

![FOD — Standards](../../../../../assets/storage-dell-fod-architecture-design-standards.svg)

## Before you begin

<!-- b1-codfod -->
Facts on this page come from **Dell Financial Services' Flex On Demand flyer** (undated; it still uses the Dell EMC name). It's the only Dell document we have for Flex On Demand. Your contract with Dell Financial Services (DFS) is the authority for your own terms.

## Sizing

| Decision | Guidance |
|---|---|
| Committed Capacity | Base it on what you use today, from the array's own capacity reports; you pay for it whatever you use |
| Buffer Capacity | Base it on realistic growth over the term; the flyer says all of it is installed on day one |
| Adding buffer | Plan for the conversation: adding buffer also raises your Committed Capacity and its payment |

## Terms to Get in Writing

- How usage is measured, how often, and by which tool
- The billing period, and how you can see the measured figures
- What happens if the measuring tool can't report
- The process and notice for adding buffer, and for the end of the term

## Monitoring

Track used capacity with the array's own tools ([PowerMax](../../powermax/index.md), [PowerStore](../../powerstore/index.md) or [PowerScale](../../powerscale/index.md)) so you can compare it with what DFS bills.

---

## See also

- [Fod — How It Works](../how-it-works/)
- [Fod — Integrations](../integrations/)
