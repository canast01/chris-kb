---
tags:
  - azure
  - cli
  - monitoring
description: "Azure CLI commands for Azure Monitor: activity log, metrics, log queries, alerts, action groups, and saving logs in a workspace."
---
# Monitor & Alerts

<div class="kb-summary">
Find out who changed something, read metrics, search logs and create alerts. The activity log goes back only 90 days unless you save it elsewhere.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

a: "Activity log\n(who changed what)"
m: "Metrics\n(numbers)"
l: "Resource logs"
w: "Log Analytics\nworkspace"
r: "Alert rule"
g: "Action group\n(who gets told)"

a -> w: "if you set it up"
l -> w: "if you set it up"
w -> r
m -> r
r -> g
```

## Who changed something?

```bash
az monitor activity-log list --resource-group <rg> --offset 24h --max-events 200 \
  --query "[?status.value=='Succeeded'].{time:eventTimestamp, who:caller, what:operationName.localizedValue, on:resourceId}" --output table

# Only one resource
az monitor activity-log list --resource-id <resource-id> --offset 7d --output table
```

Without `--offset`, you see only the last 6 hours. The log has changes, not reading, and nothing that happens inside a VM.

## Metrics

```bash
# Which metrics does this resource have?
az monitor metrics list-definitions --resource <resource-id> --query "[].name.value" --output tsv

# Processor of a VM for the last 6 hours
az monitor metrics list --resource <vm-id> --metric "Percentage CPU" \
  --aggregation Average Maximum --interval PT15M --offset 6h --output table

# How much memory is free?
az monitor metrics list --resource <vm-id> --metric "Available Memory Percentage" \
  --aggregation Average --interval PT15M --offset 6h --output table
```

For the processor, look at the maximum too. An average hides short peaks.

## Search logs

```bash
az monitor log-analytics workspace list --query "[].{name:name, id:customerId, days:retentionInDays}" --output table

# VMs whose agent hasn't reported for 15 minutes
az monitor log-analytics query --workspace <customer-id> --timespan P1D --output table \
  --analytics-query "Heartbeat | summarize last=max(TimeGenerated) by Computer | where last < ago(15m)"
```

`--workspace` wants the ID (`customerId`), not the name.

## Alerts

First the people who get told:

```bash
az monitor action-group create --resource-group <rg> --name ag-ops --short-name ops \
  --action email ops-mail ops@example.com
```

Then the rule:

```bash
az monitor metrics alert create --resource-group <rg> --name vm-shop-01-available \
  --scopes <vm-id> --condition "avg VmAvailabilityMetric < 1" \
  --window-size 5m --evaluation-frequency 1m --severity 1 \
  --action ag-ops --description "VM is down. Steps: <link to your page>"
```

```bash
az monitor metrics alert list --query "[].{name:name, on:enabled, severity:severity, actions:length(actions)}" --output table
```

A rule with 0 actions tells nobody. Test every new alert once, for example with a very low limit.

Also set up alerts for [Service Health](../../monitoring/service-health/index.md). Then you know when the problem is with Azure.

## Save logs

Resource logs are **off** until you send them somewhere:

```bash
az monitor diagnostic-settings categories list --resource <resource-id> --query "value[].{name:name, type:categoryType}" --output table
az monitor diagnostic-settings list --resource <resource-id> --output table

az monitor diagnostic-settings create --name to-workspace --resource <resource-id> \
  --workspace <workspace-resource-id> \
  --logs '[{"categoryGroup":"audit","enabled":true}]'
```

Not every resource has the group `audit`. The first command shows what there is. Every gigabyte costs money, so begin with audit logs.

For the activity log of the whole subscription: `az monitor diagnostic-settings subscription create --help`.

## Sources

- [Activity log](https://learn.microsoft.com/azure/azure-monitor/platform/activity-log)
- [Metrics of VMs](https://learn.microsoft.com/azure/virtual-machines/monitor-vm-reference)
- [Diagnostic settings](https://learn.microsoft.com/azure/azure-monitor/platform/diagnostic-settings)

## See also

- [Azure Monitoring](../../monitoring/index.md)
- [Alerts](../../monitoring/alerts/index.md)
