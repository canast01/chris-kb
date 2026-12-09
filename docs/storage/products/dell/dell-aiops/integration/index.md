---
tags:
  - dell
description: "Dell AIOps Integration reference covering Overview, CloudIQ / SCG (Inbound Telemetry), Email and Webhook Notifications, SIEM Integration, Integration..."
---
# Dell AIOps Integration

<div class="kb-summary">
Dell AIOps Integration.
*Applies to: Dell AIOps*
</div>

```d2
direction: right

inbound_how_data_arrives: "Inbound: how data arrives" {shape: rectangle}
outbound_notifications_webhooks_and_: "Outbound: notifications, webhooks and the API" {shape: rectangle}
audit_log: "Audit log" {shape: rectangle}
integration_summary: "Integration summary" {shape: rectangle}
integration_health_checks: "Integration health checks" {shape: rectangle}

inbound_how_data_arrives -> outbound_notifications_webhooks_and_
outbound_notifications_webhooks_and_ -> audit_log
audit_log -> integration_summary
integration_summary -> integration_health_checks
```

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691). Dell AIOps was called CloudIQ:
they are the same product, not two layers.

## Inbound: how data arrives

Systems send data through **secure connect gateway**, set up from each system's own management tool. VMware vCenter,
Connectrix and PowerSwitch data comes from the **Dell AIOps Collector** (a small vApp) through secure connect gateway.
SC Series and PowerVault are onboarded on the **Connectivity** page. See [Deploy](../deploy/).

## Outbound: notifications, webhooks and the API

- **Email:** each user subscribes in **Admin > Settings > Notifications**. There are no shared notification rules.
- **Webhooks:** on the **Integrations** page (DevOps or Cybersecurity DevOps role). Event types: Health Issue Change,
  Cybersecurity Ransomware Incident, Misconfiguration Issue, Configuration and System Risk Score Change. Each webhook
  has a name, payload URL, secret and server authentication. The secret signs the payload; the signature is sent in a
  header so the receiver can check it. **Test Webhook** sends a NULL payload, and deliveries can be redelivered.
- **REST API:** read-only (inventory, configuration, performance, capacity). OAuth2 client credentials from the
  Integrations page (DevOps role); the token lasts one hour and the credentials one year. See the
  [calls checked against Dell's API guide](../../apex-storage-as-a-service/operations/cli-reference/).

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
