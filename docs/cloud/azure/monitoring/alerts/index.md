---
tags:
  - azure
  - monitoring
description: "Azure alerts: action groups, metric, log and activity log alerts with commands, silence during maintenance, fewer false alarms, and why nobody got a message."
---
# Azure Alerts

<div class="kb-summary">
An alert is good if somebody must do something now. Everything else belongs in a report.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

r: "Alert rule:\nCPU over 90%"
f: "Alert fires"
p: "Processing rule:\nmaintenance?"
g: "Action group"
m: "Mail, SMS, call"
t: "Ticket system"

r -> f -> p -> g
g -> m
g -> t
```

## 1. Who gets a message?

```bash
az monitor action-group create --resource-group <rg> --name ag-oncall --short-name oncall \
  --action email team ops@example.com --action webhook tickets https://tickets.example.com/hook
az monitor action-group test-notifications create --resource-group <rg> --action-group ag-oncall \
  --alert-type metricstaticthreshold --add-action email team ops@example.com
```

- Use a group address, not the one of a single person who may be on holiday.
- At night nobody reads mail. For urgent things, use a call, the app or your on-call system.
- If too many messages go to the same number or address, Azure stops sending for a while.
- **Test it** every three months.

## 2. Which kind of alert?

| Kind | For | Speed |
|---|---|---|
| Metric | CPU, healthy servers, errors | 1 minute |
| Log search | Everything that KQL can find | Some minutes |
| Activity log | Somebody deleted or changed something | Some minutes |
| [Service Health](../service-health/index.md) | Problems at Microsoft | |
| Resource Health | One VM is no longer available | |

**Metric:**

```bash
az monitor metrics alert create --resource-group <rg> --name cpu-high --scopes <vm-id> \
  --condition "avg Percentage CPU > 90" --window-size 15m --evaluation-frequency 5m \
  --severity 2 --action <action-group-id> --description "CPU over 90% for 15 minutes. Guide: https://wiki.example.com/cpu"
```

**Log search**, for example servers that are silent:

```bash
az monitor scheduled-query create --resource-group <rg> --name server-silent --location <region> --scopes <workspace-id> \
  --condition "count 'silent' > 0" \
  --condition-query silent="Heartbeat | summarize Last=max(TimeGenerated) by Computer | where Last < ago(10m)" \
  --window-size 1h --evaluation-frequency 5m --severity 1 --action-groups <action-group-id> --auto-mitigate true
```

**Several VMs in one rule:** as the scope, choose a resource group or the subscription. New VMs are then included by themselves.

## 3. How serious?

| Severity | Meaning | Reaction |
|---|---|---|
| 0 Critical | Users can't work | Call, day and night |
| 1 Error | Part is broken | Call or app |
| 2 Warning | Soon a problem | Ticket, during the day |
| 3 Informational, 4 Verbose | Good to know | No message |

In the description, write **what to do**, with a link to the guide. At three in the morning, nobody wants to search.

## Fewer false alarms

- 15 minutes instead of 5, if a short peak isn't a problem.
- *Dynamic thresholds* learn what's normal. Good for values that are different at night and by day. They need some days to learn.
- An alert that nobody did anything about for three months: change it or delete it.
- If ten alerts come for one cause, keep the one that users notice.

## Silence during maintenance

Don't turn off the rules; nobody turns them on again. Use an **alert processing rule** with an end:

```bash
az monitor alert-processing-rule create --resource-group <rg> --name maintenance-0116 --scopes <resource-group-id> \
  --rule-type RemoveAllActionGroups --schedule-start-datetime '2027-01-16 21:30:00' --schedule-end-datetime '2027-01-17 02:00:00' \
  --schedule-time-zone "W. Europe Standard Time"
```

Alerts are still visible in the portal, but nobody gets a message. It doesn't work for Service Health.

## No message came

| Check | Where |
|---|---|
| Did the alert fire at all? | **Monitor** → **Alerts**, 30 days back |
| Is the rule turned on? Right resource? | **Alert rules** |
| Is the action group connected? | In the rule |
| Was it silenced? | **Alert processing rules** |
| Did the message arrive in spam? | Sender: `azure-noreply@microsoft.com` |
| Did it fire already? | An alert that isn't solved doesn't send a second message |
| Log search: does the query find anything? | Run it by hand, with the same period |

## Sources

- [Overview](https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-overview)
- [Action groups](https://learn.microsoft.com/azure/azure-monitor/alerts/action-groups)
- [Silence](https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-processing-rules)
- [Find problems](https://learn.microsoft.com/azure/azure-monitor/alerts/alerts-troubleshoot)

## See also

- [Azure Metrics](../metrics/index.md)
- [Log Analytics](../log-analytics/index.md)
