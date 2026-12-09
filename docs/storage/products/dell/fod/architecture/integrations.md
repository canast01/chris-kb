---
tags:
  - architecture
  - dell
description: "Dell Flex On Demand integrations: the usage-measurement tooling installed with the equipment, and the arrays it covers."
---
# FOD — Integrations

<div class="kb-summary">
What Dell Flex On Demand connects to: it's a payment model, so the only technical link is the automated usage-measurement tooling Dell installs with the equipment.

*Applies to: Dell Flex On Demand (Dell Financial Services)*
</div>

![FOD — Integrations](../../../../../assets/storage-dell-fod-architecture-integrations.svg)

## Before you begin

<!-- b1-codfod -->
Facts on this page come from **Dell Financial Services' Flex On Demand flyer** (undated; it still uses the Dell EMC name). It's the only Dell document we have for Flex On Demand. Your contract with Dell Financial Services (DFS) is the authority for your own terms.

## Integrations

| Part | What we know |
|---|---|
| Equipment | Dell storage, Intel-based PowerEdge servers, selected HCI, and PowerOne CI (at the time of the flyer) |
| Usage measurement | Automated tools installed with the equipment measure Buffer Capacity usage regularly |
| Billing | Dell Financial Services |

The flyer doesn't name the measurement tool or say how it reports to Dell. Ask your Dell account team which tool
your agreement uses and what network access it needs, then document it with your firewall rules.

---

## See also

- [Fod — How It Works](../how-it-works/)
- [Fod — Design Standards](../design-standards/)
