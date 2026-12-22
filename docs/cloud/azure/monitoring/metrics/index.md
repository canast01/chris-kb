---
tags:
  - azure
  - monitoring
description: "Azure metrics: read them in the portal and with commands, choose average, maximum or total correctly, split by dimension, and which ones to watch."
---
# Azure Metrics

<div class="kb-summary">
Metrics are numbers that Azure measures every minute, for example CPU or requests. They're free and fast.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

r: "Resource"
m: "Metrics\n(93 days)"
e: "Metrics explorer"
a: "Alert"
l: "Log Analytics\n(longer)"

r -> m: "every minute"
m -> e
m -> a
m -> l: "if you want"
```

## In the portal

The resource → **Monitoring** → **Metrics** → choose a metric, period and aggregation.

- One chart shows at most 30 days, but 93 days are stored. Change the start date to see older ones.
- **Split** by a dimension: for example storage requests by response type, or a load balancer by server.
- **Save to dashboard** or **New alert rule** from the same picture.

## With commands

First ask which ones there are. The names in commands are often different from those in the portal:

```bash
az monitor metrics list-definitions --resource <resource-id> \
  --query "[].{name:name.value, unit:unit, usual:primaryAggregationType}" --output table

az monitor metrics list --resource <vm-id> --metric "Percentage CPU" --interval PT5M --offset 6h \
  --aggregation Average Maximum --query "value[0].timeseries[0].data[].{time:timeStamp, avg:average, max:maximum}" --output table
```

Split by a dimension:

```bash
az monitor metrics list --resource <storage-id> --metric Transactions --interval PT1H --aggregation Total \
  --filter "ResponseType eq '*'" --output table
```

## Average, maximum or total?

The wrong choice hides the problem.

| Aggregation | Good for | Example |
|---|---|---|
| Average | Load over time | CPU |
| Maximum | Short peaks, full things | Percent of a limit |
| Minimum | Something must never be 0 | Healthy servers, free memory |
| Total | Counting | Requests, errors, bytes |
| Count | How many measurements there were | Rarely useful alone |

A CPU with 100 % for 5 minutes and 0 % for 55 shows only **8 %** as an average over one hour. So look at short intervals.

Not every metric knows every aggregation. `list-definitions` shows it.

## What to watch

| Resource | Metric | Warn when |
|---|---|---|
| VM | `Percentage CPU` | Over 90 % for 15 minutes |
| VM | `Available Memory Percentage` | Under 10 % |
| VM | `VmAvailabilityMetric` | Under 1 |
| VM | `OS Disk Bandwidth Consumed Percentage`, the same with `IOPS` | Over 95 % |
| Load balancer | `DipAvailability` | Under 100 |
| Application Gateway | `UnhealthyHostCount` | Over 0 |
| Storage | `Transactions`, response type not `Success` | More than usual |
| SQL Database | `cpu_percent`, `storage_percent` | Over 90 % |
| Key Vault | `Availability` | Under 100 % |

These limits are a start. Look at your own numbers for two weeks and then adjust them. A limit that rings every night is soon ignored by everybody.

**How full is the disk of the VM?** No metric from outside shows that. You need the [agent](../azure-monitor/index.md).

## Keep them longer

93 days aren't enough to compare with last year. Send them to a workspace with a [diagnostic setting](../diagnostic-settings/index.md) (`AllMetrics`). Two things to know: that costs per GB, and dimensions are lost.

## Sources

- [Metrics](https://learn.microsoft.com/azure/azure-monitor/metrics/data-platform-metrics)
- [Aggregation explained](https://learn.microsoft.com/azure/azure-monitor/metrics/metrics-aggregation-explained)
- [All metrics](https://learn.microsoft.com/azure/azure-monitor/reference/metrics-index)

## See also

- [Alerts](../alerts/index.md)
- [Dashboards](../dashboards/index.md)
