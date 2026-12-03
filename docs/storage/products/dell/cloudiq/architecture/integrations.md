---
tags:
  - architecture
  - dell
description: "Integrations reference covering Connectivity and Integration Points, Secure Connect Gateway, Email Notifications, Webhook Notifications, REST API..."
---
# CloudIQ — Integrations

<div class="kb-summary">
Integrations reference covering Connectivity and Integration Points, Secure Connect Gateway, Email Notifications, Webhook Notifications, REST API Integration and 1 more sections.

*Applies to: CloudIQ*
</div>
![CloudIQ — Integrations](../../../../../assets/storage-dell-cloudiq-architecture-integrations.svg)

## Email Notifications

CloudIQ sends alert notifications directly from Dell's mail infrastructure — no on-premises SMTP relay is required. Email notifications are set **per user** in **Admin > Settings > Notifications**: each person subscribes to event types (health change, job status change, cybersecurity risk, ransomware incident), picks a daily or weekly digest and can limit emails per day. The **Sites and Systems** filter (Admin > Settings) limits which systems they hear about. There are no shared notification rules with recipient lists (Dell white paper H15691). For a team channel, use a webhook.

## Webhook Notifications

Webhooks push events to tools such as ServiceNow and Slack. The event types are Health Issue Change, Cybersecurity
Ransomware Incident, Cybersecurity Misconfiguration Issue, Cybersecurity Configuration and Cybersecurity System Risk
Score Change (Dell white paper H15691).

Configure them on the **Integrations** page (Admin menu; DevOps or Cybersecurity DevOps role):

- **Event Type**, **Name**, **Payload URL** (where the POST goes), **Secret** and **Server Authentication**.
- The secret signs the payload: the signature is sent in a header, and the receiver checks it with its own copy of the secret.
- **Test Webhook** sends a test with a NULL payload. Deliveries are listed on the Integrations page, with a **Redeliver** button.

## REST API Integration

Common integration patterns:

| Tool | Integration Method |
|---|---|
| Splunk | CloudIQ API poller script (Python) writing JSON events to Splunk HTTP Event Collector |
| Grafana | CloudIQ API data source via Grafana JSON API plugin or custom Python proxy |
| ServiceNow | CloudIQ webhook POST to ServiceNow inbound REST API for incident creation |
| Ansible | CloudIQ API queried in playbooks for health gate checks before storage maintenance tasks |

## ServiceNow Integration

CloudIQ can automatically create ServiceNow incidents for CRITICAL alerts via the webhook notification feature. Configure as follows:

1. In ServiceNow, create or identify an **Inbound REST API** endpoint or a scripted REST API that accepts a JSON POST and creates an incident.
2. In CloudIQ, on the **Integrations** page, add a webhook with the ServiceNow endpoint as the Payload URL, and a Secret.
3. Choose the event type (for example Health Issue Change) and the systems to send.
4. Map the CloudIQ JSON payload fields (system name, alert description, severity) to ServiceNow incident fields in the ServiceNow scripted REST handler.
5. Click **Test Webhook** (it sends a NULL payload), then check the delivery on the Integrations page.

For production environments, use a ServiceNow integration user with the minimum required roles (`itil` for incident creation) rather than a shared admin account.

## Overview

CloudIQ collects telemetry natively from all Dell platforms via the Secure Connect Gateway. External integrations extend alert delivery and data access into broader operational toolsets including ITSM, observability platforms, and notification systems.

## Native Platform Integrations (Inbound via SCG)

All Dell storage and server platforms are registered in the SCG and data flows automatically.

| Platform | Connection Method | Key Data |
|---|---|---|
| PowerStore | REST API from SCG | Health score, capacity, performance, alerts |
| PowerMax / VMAX | REST API from SCG | Health score, capacity, SRDF, performance |
| PowerScale / Isilon | REST API from SCG | Health score, capacity, protocol throughput |
| Unity XT | REST API from SCG | Health score, capacity, replication status |
| Data Domain / PowerProtect | REST API from SCG | Dedup ratios, capacity, replication health |
| PowerEdge (via iDRAC) | iDRAC REST API from SCG | Server health, firmware, hardware faults |

## Aria Operations Integration

The Dell CloudIQ management pack for Aria Operations pulls health score and alert data into vROps for correlated VMware + Dell storage dashboards.

Aria Operations > Admin > Solutions > Dell CloudIQ Management Pack
- Client ID / Secret: stored in Aria Operations credential store
- Collection interval: 15 minutes

## Integration Summary

| Integration | Method | Purpose |
|---|---|---|
| PowerMax / PowerStore / PowerScale / Unity / DD | SCG telemetry (native) | Health, capacity, and performance data |
| ServiceNow | Webhook (Health Issue Change events) | Auto-ticket on CRITICAL alerts |
| Slack / Teams | Webhook notification | Real-time alert notifications to ops channel |
| Splunk / Grafana | CloudIQ REST API poller | Fleet health and capacity dashboards |
| Aria Operations | CloudIQ management pack | VMware + Dell storage correlation |
| Email | Per-user subscriptions (**Admin > Settings > Notifications**) | Event emails or a daily/weekly digest to each subscribed user |

---

## See also

- [Cloudiq — How It Works](../how-it-works/)
- [Cloudiq — Design Standards](../design-standards/)
