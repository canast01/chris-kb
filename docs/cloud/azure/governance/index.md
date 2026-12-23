---
tags:
  - azure
  - governance
description: "Azure governance: the order to build it in, how management groups, policies, roles and tags work together, and a small set of rules to start with."
---
# Azure Governance

<div class="kb-summary">
Governance means: rules that apply by themselves. Who may create what, where, with which name, and who pays for it?

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: down

mg: "Management groups:\norder"
sub: "Subscriptions:\none for each purpose"
rg: "Resource groups"
p: "Policies:\nwhat's allowed"
r: "Roles:\nwho may do it"

mg -> sub -> rg
p -> mg
r -> mg
```

## Build it in this order

1. **[Management groups](management-groups/index.md)**: two or three levels, not more.
2. **[Subscriptions](subscriptions/index.md)**: production and test separate.
3. **[Tags](tagging-standards/index.md)**: four that everybody really fills in.
4. **[Policies](azure-policy/index.md)**: first only watch, then forbid.
5. **[Exceptions](exemptions/index.md)** with an end date.
6. **[Review](compliance-review/index.md)** once a month.

## A small start

These rules bring the most and disturb the least:

| Rule | Effect |
|---|---|
| Only allowed regions | Forbid |
| No public addresses at servers | Forbid, with exceptions |
| Storage without anonymous access | Forbid |
| Tags `owner` and `environment` on resource groups | Forbid without them |
| Logs of important services go to the workspace | Repair by itself |
| VMs without backup | Only report |

## Role or policy?

| | Role (RBAC) | Policy |
|---|---|---|
| Question | **Who** may do something? | **What** may exist? |
| Applies to | One person or group | Everybody, owners too |
| Example | Anna may create VMs | Nobody may create VMs in Brazil |

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="assignments/">
  <strong>Assignments</strong>
  <span>Policy and initiative assignments scoped to management groups, subscriptions, or resource groups.</span>
</a>

<a class="kb-card" href="azure-policy/">
  <strong>Azure Policy</strong>
  <span>Define and enforce compliance rules for resource configuration, tagging, and allowed SKUs.</span>
</a>

<a class="kb-card" href="compliance-review/">
  <strong>Compliance Review</strong>
  <span>Policy compliance state review, non-compliant resource enumeration, and remediation tracking.</span>
</a>

<a class="kb-card" href="exemptions/">
  <strong>Exemptions</strong>
  <span>Time-bound or permanent exclusions from policy effects for justified non-compliant resources.</span>
</a>

<a class="kb-card" href="initiatives/">
  <strong>Initiatives</strong>
  <span>Collections of related policies deployed together as a compliance or security benchmark.</span>
</a>

<a class="kb-card" href="management-groups/">
  <strong>Management Groups</strong>
  <span>Hierarchy above subscriptions for applying policy and RBAC across multiple subscriptions.</span>
</a>

<a class="kb-card" href="subscriptions/">
  <strong>Subscriptions</strong>
  <span>Billing and access boundary; subscription layout, ownership, and governance standards.</span>
</a>

<a class="kb-card" href="tagging-standards/">
  <strong>Tagging Standards</strong>
  <span>Required and recommended tag keys, allowed values, and enforcement policy definitions.</span>
</a>
</div>

## Sources

- [Overview](https://learn.microsoft.com/azure/governance/)
- [Azure landing zones](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/)

## See also

- [Azure Security](../security/index.md)
- [Azure Cost](../cost/index.md)
