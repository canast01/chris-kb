---
tags:
  - dell
  - operations
description: "CloudIQ operational procedures: maintenance windows, connecting systems, reviewing alerts and health issues, capacity reports, notifications and..."
---
# CloudIQ — Procedures

<div class="kb-summary">
CloudIQ operational procedures: maintenance windows, connecting systems, reviewing alerts and health issues, capacity reports, notifications and inventory export.

*Applies to: CloudIQ*
</div>

> Part of the [CloudIQ](../index.md) reference.

---

```d2
direction: down
q: "What do you need to do?"
con: "Connect a system"
mnt: "Plan a maintenance window"
rev: "Review an alert or health issue"
rep: "Make a report or export"
sys: "Change it on the storage system"
ciq: "Do it in CloudIQ"
q -> con -> sys
q -> mnt -> sys
q -> rev
rev -> sys: "to clear or fix it"
q -> rep -> ciq
```

## Before you begin

- **Access:** a Dell AIOps (CloudIQ) account with the Admin or Standard role, which every user needs to sign in. Webhooks and REST API keys on the **Integrations** page also need the DevOps role (Dell white paper H15691)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Maintenance Window

!!! danger "Command that turns off alerts removed"
    It used the CloudIQ API to turn off a system's alerts, so you could miss a real fault. It wasn't checked against a Dell API guide. If you used it, check that the alerts are back on, then send a test alert. This is general safety guidance.

1. Before the window: note the current health score for all affected systems as a baseline
2. **Plan how you'll spot faults during the work.** Don't turn off every alert. If some must be paused, get approval, write down which ones and when they'll be turned back on, and make sure someone watches the storage system
3. Perform the planned maintenance on the storage system
4. Turn every paused alert back on, then check that none are still paused
5. **Send a test alert and make sure it reaches the right person.** If it doesn't, keep checking by hand until it's fixed
6. Confirm the system reconnects and health score is visible in the dashboard

---

## Connect a Storage System to CloudIQ

1. Check that the system has a valid support contract, and that you have approval to send its data to Dell
2. Find out how this type connects. PowerStore, PowerScale and Unity are set up **on the system itself**. Some others are added on the gateway's **Devices** page. See [Deploy](../deploy/index.md#connect-each-system)
3. In the system's support settings, choose your gateway. Port 9443 must be open from the system to the gateway
4. Turn on the **cloud monitoring** option on the system, if it has one
5. In CloudIQ, go to **Monitor > Infrastructure** and check that it's there, with a recent Last Contact Time
6. Send a **test alert** from the system, and add the system to your own list

## Review an Alert

Alerts in CloudIQ come from the system. They can only be acknowledged, unacknowledged and cleared **on the system itself**, not in CloudIQ (Dell white paper H15691).

1. In the CloudIQ portal, open the alerts list under **Monitor**
2. Use the Filter icon to narrow by date range, system or product type
3. Select the **Details** icon to see more about the alert
4. Acknowledge or clear it in the system's own management tool (for example Unisphere). CloudIQ shows it as Acknowledged after the system next reports
5. Track the work in your ITSM ticket; CloudIQ has no alert owner or notes field in the paper

## Create a Custom Capacity Report

1. For a one-off export: go to **Monitor > Infrastructure**, choose **Capacity** in the drop-down, filter the systems, and select the **Export CSV** icon (top right)
2. For a report you can keep and schedule: go to **Reports > Create/View My Reports** (the Report Browser) and add a table or line chart with the capacity data you need
3. Export the report as PDF or CSV, or schedule it to be emailed to a list of recipients (Dell white paper H15691)
4. Confirm delivery by checking the inbox after the first scheduled run

## Capacity and Health Notifications

CloudIQ has no threshold rules to create. Each user subscribes to health change and other notifications in **Admin > Settings > Notifications** (daily or weekly digest, emails per day, health impact level), and CloudIQ predicts time to full on the **Capacity Approaching Full** tile on the Home page (Dell white paper H15691). For a team channel, add a webhook on the **Integrations** page.

## Review Performance Anomaly

1. Go to **Monitor > Infrastructure**, choose **Performance** in the drop-down, and open the system. CloudIQ marks performance anomalies on its system and pool performance charts
2. Click the anomaly to open the detail view — review the contributing metrics (latency, IOPS, bandwidth) and the time range
3. Correlate the anomaly start time with any change activity recorded in the ITSM change log
4. If the anomaly matches a known change or maintenance window, record that in the ITSM ticket
5. If the anomaly is unexplained, drill into the affected volumes or hosts for further investigation and open a Dell support case if needed
6. Document the outcome in the ITSM ticket

## Act on a Health Issue

1. Go to **Monitor > Health Issues** (grouped by system, or not grouped)
2. Select the **Details** icon on the issue to see the recommended remediation (Dell white paper H15691)
3. Plan the fix and do it in an approved change window
4. If you need Dell, open a service request through Dell support. Open requests are listed on the **Service Requests** page under Monitor
5. After the fix, check that the issue is no longer listed and the system's health score has recovered

## Export System Inventory Report

1. Go to **Monitor > Infrastructure** and choose **Inventory** in the drop-down
2. Filter the systems if needed (or leave unfiltered for all)
3. Select the **Export CSV** icon (top right). The view shows system code version, location, site and contract status (Dell white paper H15691)
4. Use the CSV for asset audits, CMDB updates, or capacity planning reviews

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Cloudiq — Health Checks](health-checks.md)
- [Cloudiq — CLI Reference](cli-reference.md)
- [Cloudiq — Common Issues](../troubleshooting/common-issues.md)
