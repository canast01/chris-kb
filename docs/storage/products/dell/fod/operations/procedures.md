---
tags:
  - dell
  - operations
description: "Dell Flex On Demand procedures: agreeing capacities, the monthly usage review, and requesting more Buffer Capacity."
---
# FOD — Procedures

<div class="kb-summary">
Flex On Demand procedures are commercial, not technical: agreeing capacities, reviewing usage, and asking Dell Financial Services for more Buffer Capacity.

*Applies to: Dell Flex On Demand (Dell Financial Services)*
</div>

## Before you begin

<!-- b1-codfod -->
Facts on this page come from **Dell Financial Services' Flex On Demand flyer** (undated; it still uses the Dell EMC name). It's the only Dell document we have for Flex On Demand. Your contract with Dell Financial Services (DFS) is the authority for your own terms.

## Agree the Capacities

```mermaid
flowchart LR
    A["Agree Committed and<br/>Buffer Capacity"] --> B["Review usage<br/>monthly"] --> C["Buffer mostly used?<br/>Request more"]
```

With your Dell or DFS account manager, set the **Committed Capacity** (what you need now) and the **Buffer Capacity**
(future needs). Size both from the array's real usage figures. See [Design Standards](../architecture/design-standards.md).

## Review Usage Monthly

Follow the routine in [Health Checks](health-checks.md) and keep the results; they're your evidence if a bill looks
wrong.

## Request More Buffer Capacity

When usage consistently takes most of the buffer, ask your account manager. According to the flyer, when more buffer
is installed your Committed Capacity and its payment increase. Get the new figures in writing before work starts.

## Verify

- The agreement shows the current Committed and Buffer Capacity
- The array reports the installed capacity the agreement describes

---

## See also

- [Fod — Health Checks](../health-checks/)
- [Fod — CLI Reference](../cli-reference/)
- [Fod — Common Issues](../../troubleshooting/common-issues/)
