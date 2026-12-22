---
tags:
  - azure
  - monitoring
description: "Azure monitoring: metrics and logs, what to turn on first for every subscription, which page for which question, and what costs money."
---
# Azure Monitoring

<div class="kb-summary">
Monitoring answers three questions: Does it work now? What happened? Who gets a message if something breaks?

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

r: "Your resources"
m: "Metrics\n(numbers)"
l: "Logs\n(texts)"
a: "Alerts"
p: "You"
w: "Workbooks"

r -> m
r -> l
m -> a
l -> a
a -> p: "message"
l -> w
```

## Turn this on first

1. One **Log Analytics workspace** for each region or environment. See [Log Analytics](log-analytics/index.md).
2. Send the **activity log** there. Azure itself keeps it for only 90 days. See [Activity Log](activity-log/index.md).
3. An **action group** with people who really react. See [Alerts](alerts/index.md).
4. An alert for **problems at Microsoft**. See [Service Health](service-health/index.md).
5. **Diagnostic settings** for important services: Key Vault, firewall, databases, load balancers. See [Diagnostic Settings](diagnostic-settings/index.md).
6. The **agent** on all VMs. See [Azure Monitor](azure-monitor/index.md).

Do steps 5 and 6 with Azure Policy. Otherwise new resources are forgotten.

## Which question?

| Question | Look here |
|---|---|
| Is Azure broken, or is it us? | [Service Health](service-health/index.md) |
| Who changed or deleted that? | [Activity Log](activity-log/index.md) |
| Is the server busy? | [Metrics](metrics/index.md) |
| What does the error message in the log say? | [Log Analytics](log-analytics/index.md) |
| Why did nobody get a message? | [Alerts](alerts/index.md) |

## What costs money?

| Costs nothing | Costs |
|---|---|
| Metrics of Azure services | Logs, for each GB that you send |
| Activity log for 90 days | Logs for a longer time |
| Service Health and Resource Health alerts | Metric and log alerts, SMS, calls |

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="azure-monitor/">
  <strong>Azure Monitor</strong>
  <span>How it fits together, agent on VMs</span>
</a>

<a class="kb-card" href="metrics/">
  <strong>Azure Metrics</strong>
  <span>Numbers every minute</span>
</a>

<a class="kb-card" href="log-analytics/">
  <strong>Log Analytics</strong>
  <span>Search in logs with KQL</span>
</a>

<a class="kb-card" href="activity-log/">
  <strong>Activity Log</strong>
  <span>Who did what in Azure</span>
</a>

<a class="kb-card" href="diagnostic-settings/">
  <strong>Diagnostic Settings</strong>
  <span>Send logs of a service somewhere</span>
</a>

<a class="kb-card" href="alerts/">
  <strong>Alerts</strong>
  <span>Get a message at the right time</span>
</a>

<a class="kb-card" href="service-health/">
  <strong>Service Health</strong>
  <span>Problems and maintenance at Microsoft</span>
</a>

<a class="kb-card" href="workbooks/">
  <strong>Workbooks</strong>
  <span>Reports you can click through</span>
</a>

<a class="kb-card" href="dashboards/">
  <strong>Dashboards</strong>
  <span>One picture for the wall</span>
</a>

</div>

## Sources

- [Azure Monitor](https://learn.microsoft.com/azure/azure-monitor/fundamentals/overview)
- [What costs money](https://learn.microsoft.com/azure/azure-monitor/fundamentals/cost-usage)

## See also

- [Azure Backup and DR](../backup-dr/index.md)
- [Azure Networking](../networking/index.md)
