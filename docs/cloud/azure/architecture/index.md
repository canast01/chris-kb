---
tags:
  - azure
  - architecture
description: "Azure architecture: which page answers which question, the most important decisions, and which of them are hard to change later."
---
# Azure — Architecture

<div class="kb-summary">
How Azure is built, which standards to agree on before you start, and how it connects to the rest of your company.

*Applies to: Azure*
</div>

```d2
direction: down

t: "Tenant (Entra ID):\nwho are you?"
m: "Management groups:\nrules"
s: "Subscription:\nbill and border"
r: "Resource group:\nwhat lives and dies together"
x: "Resource:\nVM, disk, network"

t -> m -> s -> r -> x
```

## Decide carefully, because it's hard to change

| Decision | Why it's hard |
|---|---|
| Address ranges of the networks | Overlapping networks can't be connected |
| Region | Moving means building new |
| Names of resources | Usually can't be changed |
| Tenant | A move deletes all rights |
| Availability zone of a VM | Needs downtime |

Easy to change: size of a VM, tags, budgets, policies in the mode *Audit*.

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Management hierarchy, hub-spoke networking, compute, identity, HA, and DR patterns.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>ExpressRoute, on-premises connectivity, and third-party integrations.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Naming conventions, tagging policy, subscription design, and security baselines.</span></a>
</div>

## Sources

- [Architecture Center](https://learn.microsoft.com/azure/architecture/)
- [Well-Architected Framework](https://learn.microsoft.com/azure/well-architected/)

## See also

- [Azure Governance](../governance/index.md)
- [Azure — Subscription and Landing Zone Setup](../deploy/index.md)
