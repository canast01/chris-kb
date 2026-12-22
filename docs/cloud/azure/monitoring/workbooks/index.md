---
tags:
  - azure
  - monitoring
description: "Azure workbooks: use the ready ones, build your own with parameters, share it, keep it in Git, and fix empty or broken tiles."
---
# Azure Workbooks

<div class="kb-summary">
A workbook is a report that you can click through: text, tables and charts, with fields to choose the period or the server.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

p: "Fields:\nperiod, server"
q1: "Table"
q2: "Chart"
d: "Logs, metrics,\nResource Graph"

p -> q1
p -> q2
d -> q1
d -> q2
```

## Use what's there

**Monitor** → **Workbooks** → **Public Templates**. Many are good enough:

| Workbook | Shows |
|---|---|
| Virtual machines: performance | CPU, memory, disk of all VMs |
| Log Analytics workspace: usage | What fills the workspace |
| Advisor: Service Retirement | Which of your services end soon |
| Advisor: Cost optimization | Where you waste money |
| Key Vault, Storage insights | Load and errors |

## Workbook, dashboard or Grafana?

| | For |
|---|---|
| Workbook | Searching for causes, monthly reports, explaining |
| [Dashboard](../dashboards/index.md) | A quick look, a screen on the wall |
| Grafana | If your team knows it already. *Dashboards with Grafana* is in the portal at no extra cost |

## Build your own

1. **Monitor** → **Workbooks** → **New**.
2. **Add parameters**: one field `TimeRange` (*Time range picker*), one field `Workspace` (*Resource picker*), and one `Server` (*Drop down*) with this query:

```kusto
Heartbeat | distinct Computer | order by Computer asc
```

3. **Add query**, choose the workspace from the field `Workspace`, and as the time range the field `TimeRange`:

```kusto
Perf
| where Computer == "{Server}"
| where ObjectName == "Processor" or ObjectName == "Processor Information"
| where CounterName == "% Processor Time" and InstanceName == "_Total"
| summarize avg(CounterValue) by bin(TimeGenerated, {TimeRange:grain})
| render timechart
```

4. **Add text** above it: what do I see, what's normal, what do I do if it isn't?
5. **Save** in a resource group of the team.

`{Server}` is replaced by what the user chose. If several can be chosen, write `| where Computer in ({Server})`.

## Share

A workbook is a resource in Azure. The reader needs the role **Workbook Reader** for it **and** rights to read the data. If a colleague sees empty tiles, the second one is missing.

## Keep it in Git

Someone changes a workbook by mistake, and there's no undo. In the editor: **Advanced Editor** `</>` → **ARM Template** → save the file in Git. Then you can roll it out to other subscriptions too:

```bash
az deployment group what-if --resource-group <rg> --template-file workbook.json
az deployment group create --resource-group <rg> --template-file workbook.json
```

IDs of workspaces are often fixed in the file. Replace them with parameters.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Tile is empty | No data in this period, or no right to read | Open the query with **Logs** and run it there |
| "Query failed" with a field | Field has no value | Set a default value |
| Very slow | Many queries over a long time | Shorter default period, tabs instead of one long page |
| Shows other numbers than the portal | Different time zone or aggregation | Write both next to the chart |
| Deleted | | For some time, you find it in the recycle bin: **Workbooks** → **Open recycle bin**. Otherwise from Git |

## Sources

- [Overview](https://learn.microsoft.com/azure/azure-monitor/visualize/workbooks-overview)
- [Parameters](https://learn.microsoft.com/azure/azure-monitor/visualize/workbooks-parameters)
- [Rights](https://learn.microsoft.com/azure/azure-monitor/visualize/workbooks-overview#access-control)
- [Roll out with a file](https://learn.microsoft.com/azure/azure-monitor/visualize/workbooks-automate)

## See also

- [Log Analytics](../log-analytics/index.md)
- [Dashboards](../dashboards/index.md)
