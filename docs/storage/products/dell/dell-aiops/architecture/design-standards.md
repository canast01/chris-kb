---
tags:
  - architecture
  - dell
description: "Dell AIOps prerequisites, operating model and configuration checklist."
---
# Dell AIOps — Design Standards

<div class="kb-summary">
Dell AIOps prerequisites, operating model and configuration checklist.

*Applies to: Dell AIOps*
</div>
![Dell AIOps — Design Standards](../../../../../assets/storage-dell-dell-aiops-architecture-design-standards.svg)

Source: Dell white paper "Dell AIOps: A Detailed Review" (H15691). Dell AIOps is the new name of CloudIQ: one
product, no separate AIOps appliance.

## Prerequisites

| Requirement | Detail |
|---|---|
| Contract | Valid ProSupport (or higher) contract; Dell AIOps is included at no extra charge. Some features (for example VxRail cluster updates) are licensed separately |
| Connectivity | Each system connected through secure connect gateway; SC Series and PowerVault onboarded on the Connectivity page; VMware and switches through the Dell AIOps Collector |
| Supported systems | Check the models and minimum code versions in the paper's requirements table |
| Portal access | Every user needs the Admin or Standard role; DevOps for webhooks and the API |

## Operating model

- Work from **health issues** and their recommended remediation, not from a "recommendations" list: there isn't one
  to assign, acknowledge or dismiss.
- Alerts are acknowledged and cleared **on the system itself**.
- Email is per user; team routing uses webhooks.

The team standards (tags, response times by health score, alert routing, change management, reporting) are on the
[Standards](../../design-standards/) page.

## Configuration checklist

- [ ] All systems connected and scored under **Monitor > Infrastructure**
- [ ] Portal access verified for the storage team and on-call engineers
- [ ] On-call engineers subscribed to notifications; ITSM webhook tested
- [ ] Weekly health review scheduled

---

## See also

- [Dell Aiops — How It Works](../how-it-works/)
- [Dell Aiops — Integrations](../integrations/)
- [Dell Aiops — Deploy](../../deploy/)
