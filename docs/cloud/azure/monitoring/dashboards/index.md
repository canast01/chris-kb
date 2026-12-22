---
tags:
  - azure
  - monitoring
description: "Azure dashboards: what belongs on one, build and share it, save it as a file, and when a workbook or Grafana is the better choice."
---
# Azure Dashboards

<div class="kb-summary">
A dashboard shows the most important values on one page of the portal. It's for a quick look, not for searching causes.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

m: "Metrics chart"
l: "Log query"
h: "Resource health"
t: "Text and links"
d: "Dashboard"
s: "Team"

m -> d
l -> d
h -> d
t -> d
d -> s: "share"
```

## What belongs on it?

One question for each dashboard: **Is my service working right now?** Six to ten tiles are enough.

| Row | Content |
|---|---|
| Top | What users notice: failed requests, response time, healthy servers |
| Middle | Load: CPU, disk, connections |
| Bottom | Newest alerts, links to guides, telephone numbers |

If somebody must think about what a tile means, write it in the title: "Free disk space, under 10 % is bad" and not "Perf 3".

## Build

1. **Dashboard** in the menu of the portal → **Create** → **Custom**.
2. From the gallery, drag tiles for text, clock or lists.
3. Charts: open [Metrics](../metrics/index.md) at the resource, set the chart, **Save to dashboard**.
4. Tables: run the query in [Log Analytics](../log-analytics/index.md), **Save** → **Pin to Azure dashboard**.
5. Set the period at the top. It applies to all charts, except those with their own.

## Share

A new dashboard is private. With **Share**, it becomes a resource in a resource group. Then:

- The team needs **Reader** on the dashboard **and** on the resources in it. Otherwise tiles stay empty.
- Everybody with Contributor rights can change it. For important ones, give only Reader.
- To give it to people without access to Azure, use a report or Grafana.

## Save it as a file

**Export** → **Download** gives a JSON file. Keep it in Git. With **Upload** you get it back. For another environment, replace the IDs of subscription and resource group in the file.

```bash
az extension add --name portal
az portal dashboard list --query "[].{name:name, title:tags.\"hidden-title\", group:resourceGroup}" --output table
az portal dashboard show --resource-group <rg> --name <name> > dashboard.json
```

## Something better?

| You want | Use |
|---|---|
| Choose fields, search for causes, monthly report | [Workbook](../workbooks/index.md) |
| Nicer charts, ready dashboards for Kubernetes, one screen on the wall | *Dashboards with Grafana* in the portal, no extra cost |
| Mix Azure with Prometheus, AWS or others | Azure Managed Grafana |
| A message if something breaks | [Alert](../alerts/index.md). Nobody looks at a dashboard all night |

## Clean up twice a year

Look at the list with the command above. Does anybody still use it? Do the resources in it still exist? A tile "Resource not found" makes people stop trusting the whole page.

## Sources

- [Create](https://learn.microsoft.com/azure/azure-portal/azure-portal-dashboards)
- [Share](https://learn.microsoft.com/azure/azure-portal/azure-portal-dashboard-share-access)
- [Grafana in the portal](https://learn.microsoft.com/azure/azure-monitor/visualize/visualize-use-grafana-dashboards)

## See also

- [Azure Workbooks](../workbooks/index.md)
- [Azure Metrics](../metrics/index.md)
