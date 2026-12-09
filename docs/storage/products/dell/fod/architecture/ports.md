---
tags:
  - fod
  - dell
  - feature-on-demand
  - networking
  - firewall
  - ports
description: "Dell Flex On Demand network ports: none documented for the payment model; ask Dell what the usage-measurement tooling needs."
---
# Dell FOD — Ports and Network Requirements

<div class="kb-summary">
Network ports for Dell Flex On Demand: none of its own; the usage-measurement tooling's needs aren't in the flyer, so get them from Dell for your agreement.

*Applies to: Dell Flex On Demand (Dell Financial Services)*
</div>

![Dell FOD — Ports and Network Requirements](../../../../../assets/storage-dell-fod-architecture-ports.svg)

## Before you begin

<!-- b1-codfod -->
Facts on this page come from **Dell Financial Services' Flex On Demand flyer** (undated; it still uses the Dell EMC name). It's the only Dell document we have for Flex On Demand. Your contract with Dell Financial Services (DFS) is the authority for your own terms.

## Ports

Flex On Demand is a payment model, so it has **no ports of its own**. The flyer says usage is measured by automated
tools installed with the equipment, but doesn't say what network access they need.

| What | Where to find it |
|---|---|
| The array's own management and service ports | The array's section: [PowerMax](../../powermax/index.md), [PowerStore](../../powerstore/index.md) or [PowerScale](../../powerscale/index.md) |
| Whatever the usage-measurement tooling needs | Ask your Dell account team, for your agreement |

Don't open ports on a guess; get the list from Dell in writing.

---

## See also

- [Dell FOD — Architecture](../how-it-works/)
- [Dell COD — Ports](../../cod/architecture/ports.md)
- [Dell PowerStore — Ports](../../powerstore/architecture/ports.md)
