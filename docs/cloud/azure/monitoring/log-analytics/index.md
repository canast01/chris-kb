---
tags:
  - azure
  - monitoring
description: "Azure Log Analytics: create a workspace, how long to keep logs and what it costs, KQL to start with, useful searches, and find out what fills the workspace."
---
# Log Analytics

<div class="kb-summary">
A Log Analytics workspace is a database for logs. You search in it with the language KQL.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

a: "Agent on VMs"
b: "Azure services"
c: "Activity log"
w: "Workspace"
q: "KQL search"
al: "Alerts"
wb: "Workbooks"

a -> w
b -> w
c -> w
w -> q
w -> al
w -> wb
```

## Create

```bash
az monitor log-analytics workspace create --resource-group <rg> --workspace-name <ws> --location <region> --retention-time 90
```

**How many?** As few as possible, because it's easier to search in one. Reasons for a second one: data must stay in another country, or another company owns the data. Security logs in Microsoft Sentinel are often separate too, because Sentinel charges for everything in its workspace.

## How long, and how expensive?

| Kind of table | For | Search |
|---|---|---|
| Analytics | What you need every day, and for alerts | Up to 2 years |
| Basic | Much data that you rarely look at | 30 days, you pay for each search |
| Auxiliary | Only because a rule demands it | Slow, you pay for each search |

- Keeping up to 31 days is included in the price for receiving data. Less saves nothing.
- For the long term, every table can keep data for up to 12 years. To read it later, you start a *search job*.

```bash
az monitor log-analytics workspace table update --resource-group <rg> --workspace-name <ws> --name Syslog --retention-time 90 --total-retention-time 365
```

### What fills it?

```kusto
Usage
| where TimeGenerated > ago(30d) and IsBillable == true
| summarize GB = round(sum(Quantity) / 1000, 1) by DataType
| order by GB desc
```

Usually it's two or three tables. Reduce them **at the source**: fewer events in the data collection rule.

A **daily limit** (*daily cap*) protects from surprises. But when it's reached, **nothing more is collected for the rest of the day**, no security logs either. It continues at an hour that Azure sets. Set it high, and make an alert for it.

## KQL in ten minutes

You start with a table and send the result from one line to the next:

```kusto
Syslog                                  // table
| where TimeGenerated > ago(1h)         // always limit the time first
| where SeverityLevel in ("err", "crit")
| project TimeGenerated, Computer, ProcessName, SyslogMessage
| order by TimeGenerated desc
| take 50
```

| Word | Does |
|---|---|
| `where` | Keeps only matching lines |
| `project` | Chooses columns |
| `summarize count() by X` | Counts for each X |
| `bin(TimeGenerated, 5m)` | Groups in steps of 5 minutes |
| `extend` | Calculates a new column |
| `join` | Connects two tables |
| `render timechart` | Draws a chart |
| `has` | Contains this **word**. Faster than `contains` |

## Useful searches

Servers that are silent:

```kusto
Heartbeat
| summarize Last = max(TimeGenerated) by Computer
| where Last < ago(10m)
```

Failed Windows sign-ins:

```kusto
SecurityEvent
| where TimeGenerated > ago(1d) and EventID == 4625
| summarize Count = count(), Accounts = make_set(TargetAccount, 10) by IpAddress
| order by Count desc
```

Disks with little space:

```kusto
Perf
| where TimeGenerated > ago(15m)
| where CounterName in ("% Free Space", "% Used Space")
| summarize arg_max(TimeGenerated, CounterValue) by Computer, InstanceName, CounterName
| where (CounterName == "% Free Space" and CounterValue < 10) or (CounterName == "% Used Space" and CounterValue > 90)
```

With a command, for scripts. It needs the **customer ID** of the workspace, not its name:

```bash
WS=$(az monitor log-analytics workspace show --resource-group <rg> --workspace-name <ws> --query customerId --output tsv)
az monitor log-analytics query --workspace "$WS" --analytics-query "Heartbeat | summarize max(TimeGenerated) by Computer" --timespan PT1H --output table
```

## Who may read?

Logs can contain names, addresses and sometimes passwords. Give **Log Analytics Reader** only to few people. Others can open the logs from *their* resource, and then see only what belongs to it.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Table doesn't exist | No data has ever arrived | Check agent or diagnostic setting |
| New data is missing | Some minutes of delay are normal | Wait up to 15 minutes, then look at the source |
| Nothing since this morning | Daily limit | `Operation \| where Detail has "OverQuota"` |
| Search is slow or stops | Too much time, `contains`, `search *` | Time first, `has`, exact table |

## Sources

- [Workspaces](https://learn.microsoft.com/azure/azure-monitor/logs/log-analytics-workspace-overview)
- [How long data is kept](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure)
- [Find out what costs](https://learn.microsoft.com/azure/azure-monitor/logs/analyze-usage)
- [KQL](https://learn.microsoft.com/kusto/query/tutorials/learn-common-operators)

## See also

- [Alerts](../alerts/index.md)
- [Workbooks](../workbooks/index.md)
