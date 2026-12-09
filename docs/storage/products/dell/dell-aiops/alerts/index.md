---
tags:
  - dell
description: "Dell AIOps: AI-Generated Alerts, Anomaly Detection, and Correlation reference covering Alert Correlation, Predicted Failure Alerts, Acknowledging and..."
---
# Dell AIOps: AI-Generated Alerts, Anomaly Detection, and Correlation

<div class="kb-summary">
Dell AIOps: AI-Generated Alerts, Anomaly Detection, and Correlation.
*Applies to: Dell AIOps*
</div>

```d2
direction: right

alerts: "Alerts" {shape: rectangle}
health_issues_and_the_health_score: "Health issues and the health score" {shape: rectangle}
anomaly_detection: "Anomaly detection" {shape: rectangle}
common_alert_issues: "Common alert issues" {shape: rectangle}

alerts -> health_issues_and_the_health_score
health_issues_and_the_health_score -> anomaly_detection
anomaly_detection -> common_alert_issues
```

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691). The REST API is read-only, so it
can't acknowledge or dismiss anything. Earlier versions of this page had API calls to do that, with made-up output;
they were removed.

## Alerts

The alerts list (under **Monitor**) shows the alerts that the monitored systems send. Use the Filter icon to narrow it
by date range, system or product type, and the **Details** icon for more information.

- Alerts come from the system. They can only be **acknowledged, unacknowledged and cleared on the system itself**,
  for example in Unisphere. Dell AIOps shows the state the system reports (Acknowledged or Unacknowledged).
- Alerts from PowerVault and Connectrix systems aren't supported yet.
- Record the investigation in your ITSM ticket. The paper doesn't describe notes, owners or feedback on alerts in
  Dell AIOps.

## Health issues and the health score

Health issues are what Dell AIOps finds itself. Each has a **recommended remediation** in its details window
(**Monitor > Health Issues**).

The health score runs from 100 to 0. It is **100 minus the single issue with the greatest impact**, across five
categories:

| Category | Example issue |
|---|---|
| Components | Faulty cables and fans |
| Configuration | Non-HA host connections |
| Capacity | Pools or clusters that are oversubscribed and reaching full |
| Performance | Storage groups not meeting their SLO |
| Data Protection | Replication and snapshot schedules not being met |

| Score | Range |
|---|---|
| Good (green) | 95 to 100 |
| Fair (yellow) | 71 to 94 |
| Poor (red) | 0 to 70 |

A blue dash means a newly added system without a score yet. A gray number means a connectivity problem, so the score
is uncertain: check the system's connectivity. Not every product supports every category (for example PowerEdge and
PowerSwitch support only Components).

## Anomaly detection

- **Performance anomalies:** Dell AIOps compares current performance with history and flags values outside the normal
  range (all storage platforms, networking devices and PowerEdge servers).
- **Performance impacts:** for PowerMax/VMAX, PowerStore, VxRail, Unity XT, PowerScale and PowerFlex, it checks
  whether a latency increase comes from a workload change or from competing resources, and names the storage objects
  most likely causing the contention.
- **Capacity anomalies:** an hourly analysis looks for a sudden surge in capacity use that could cause data
  unavailability.
- **Capacity full prediction:** a daily analysis predicts, within a quarter, when capacity will be full.

The paper doesn't describe dismissing anomalies or training the model, so there are no steps for that here.

## Common alert issues

| Issue | Likely cause | Fix |
|---|---|---|
| Alert still shown after the fix | The system hasn't reported the cleared state yet | Clear it on the system itself, then wait for the system's next upload |
| No alerts from a PowerVault or Connectrix system | Not supported yet | Watch alerts in the system's own tool |
| Health score shown in gray | Connectivity problem | Check the system's connectivity to Dell AIOps |
| User doesn't get alert emails | Email is per user | The user subscribes in **Admin > Settings > Notifications** and checks the Sites and Systems filter |
