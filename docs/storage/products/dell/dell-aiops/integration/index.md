---
tags:
  - dell
description: "How data gets into Dell AIOps, and how mail, webhooks and the read-only REST API send it to your other tools."
---
# Dell AIOps Integration

<div class="kb-summary">
How data gets into Dell AIOps, and how it reaches your other tools.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

```d2
direction: right
g: "Secure connect gateway"
c: "Dell AIOps Collector"
d: "Dell AIOps" {shape: cloud}
e: "Mail: each user subscribes"
w: "ServiceNow, Teams, Slack"
m: "Splunk, Grafana"
c -> g -> d: "data in"
d -> e: "mail"
d -> w: "webhook"
m -> d: "read-only REST API"
```

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691.13, September 2026). Dell AIOps used to be called CloudIQ.
They are the same product.

## Inbound: how data arrives

Systems send data through **secure connect gateway**, set up from each system's own management tool. VMware vCenter,
Connectrix and PowerSwitch data comes from the **Dell AIOps Collector** (a small vApp) through secure connect gateway.
SC Series and PowerVault are onboarded on the **Connectivity** page. See [Deploy](../deploy/index.md).

## Outbound: notifications, webhooks and the API

- **Email:** each user subscribes in **Admin > Settings > Notifications**. There are no shared notification rules.
- **Webhooks:** on the **Integrations** page (DevOps or Cybersecurity DevOps role). Event types: Health Issue Change,
  Cybersecurity Ransomware Incident, Misconfiguration Issue, Configuration and System Risk Score Change. Each webhook
  has a name, payload URL, secret and server authentication. The secret signs the payload; the signature is sent in a
  header so the receiver can check it. **Test Webhook** sends a NULL payload, and deliveries can be redelivered.
- **REST API:** read-only (inventory, configuration, performance, capacity). OAuth2 client credentials from the
  Integrations page (DevOps role); the token lasts one hour and the credentials one year. See the
  [calls checked against Dell's API guide](../../apex-storage-as-a-service/operations/cli-reference.md).

## Connect a tool

| Tool | How |
|---|---|
| ServiceNow | A webhook to an endpoint you build. [Steps](../architecture/integrations.md) |
| Slack | A webhook. The Integrations page has a Documentation link with a short guide for ServiceNow and Slack |
| Splunk, Grafana | A script that reads the REST API and passes the data on |
| Ansible | Read the REST API in a playbook, for example to check a system before maintenance. **A good score doesn't approve a change** |

A CloudIQ add-on for VMware Aria Operations was described here before. We couldn't confirm the settings, so check Dell's and Broadcom's sites if you need one.

## Audit log

The **Audit Log** (Admin role only) tracks activity in the Dell AIOps UI: time, action type, user, status and message.
The paper doesn't describe exporting it or an API for it, so the audit-log API call that was here was removed. Check
the current UI and Dell's API reference before you plan SIEM forwarding.

## Integration summary

| Integration | Direction | How |
|---|---|---|
| Secure connect gateway / Collector | Inbound | System data to Dell AIOps |
| ServiceNow | Outbound | Webhook (for example Health Issue Change) to a ServiceNow endpoint that creates incidents |
| Teams / Slack / PagerDuty | Outbound | Webhook to the tool, or a relay that translates the payload |
| Email | Outbound | Per-user subscriptions |
| Monitoring tools (Splunk, Grafana and others) | Pull | Read-only REST API |

## Integration health checks

Check these in the monthly ops review:

- Each webhook: **Test Webhook**, then check the delivery status on the Integrations page
- API client credentials: note the expiry (one year after creation) and replace them in time
- Collectors: status in the **Collectors** section (Admin menu); update when a newer version is listed under
  **Manage > System Updates > Collector**
