---
tags:
  - architecture
  - dell
description: "Dell AIOps is embedded in CloudIQ — integrations are shared. Supported Dell array types, notification channels, and the APEX Console API are the key..."
---
# Dell AIOps — Integrations

<div class="kb-summary">
Dell AIOps is embedded in CloudIQ — integrations are shared. Supported Dell array types, notification channels, and the APEX Console API are the key integration surfaces.

*Applies to: Dell AIOps*
</div>
![Dell AIOps — Integrations](../../../../../assets/storage-dell-dell-aiops-architecture-integrations.svg)

## Integration with ServiceNow CMDB

- Dell AIOps (formerly CloudIQ; one product) sends events to ServiceNow through a **webhook** set on the Integrations page (DevOps role), for example Health Issue Change events (Dell white paper H15691)
- The webhook posts JSON to a ServiceNow endpoint you build (for example a scripted REST API) that creates the incident; the paper doesn't describe a built-in ServiceNow connector or CMDB table mapping
- Map Dell AIOps system names to your CMDB CI names in that endpoint so incidents land on the right CI
- Check the signature header with the webhook Secret, and use **Test Webhook** (NULL payload) to test

---

## See also

- [Dell Aiops — How It Works](../how-it-works/)
- [Dell Aiops — Design Standards](../design-standards/)
