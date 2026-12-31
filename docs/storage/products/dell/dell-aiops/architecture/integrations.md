---
tags:
  - architecture
  - dell
description: "Send Dell AIOps (formerly CloudIQ) events to ServiceNow with a webhook, step by step."
---
# Dell AIOps — Integrations

<div class="kb-summary">
Send Dell AIOps events to ServiceNow with a webhook. For emails, other tools and the REST API, see [Integration](../integration/index.md).

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>
![Dell AIOps — Integrations](../../../../../assets/storage-dell-dell-aiops-architecture-integrations.svg)

## ServiceNow

1. In ServiceNow, build an endpoint (for example a scripted REST API) that takes a JSON POST and creates an incident
2. Use a separate ServiceNow account for it, with only the rights it needs. Don't share an admin account
3. In Dell AIOps, open **Integrations** and add a webhook. Enter the event type, a name, the payload URL, a secret and the server authentication
4. Choose which systems to include
5. In the endpoint, match the system name, issue text and severity to the incident fields
6. Click **Test Webhook**, then check the delivery on the Integrations page. The test sends an empty (NULL) message, so your endpoint must accept one

## Good to know

- Dell AIOps (formerly CloudIQ; one product) sends events to ServiceNow through a **webhook** set on the Integrations page (DevOps role), for example Health Issue Change events (Dell white paper H15691)
- The webhook posts JSON to a ServiceNow endpoint you build (for example a scripted REST API) that creates the incident; the paper doesn't describe a built-in ServiceNow connector or CMDB table mapping
- Map Dell AIOps system names to your CMDB CI names in that endpoint so incidents land on the right CI
- Check the signature header with the webhook Secret, and use **Test Webhook** (NULL payload) to test

---

## See also

- [Integration](../integration/index.md)
- [How It Works](how-it-works.md)
