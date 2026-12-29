---
tags:
  - dell
description: "Build, schedule, export and mail reports in Dell AIOps, with suggested reports for your team."
---
# Dell AIOps — Reporting

<div class="kb-summary">
Build, schedule, export and mail reports in Dell AIOps.

*Applies to: Dell AIOps*
</div>

```d2
direction: right
v: "Any view"
r: "Report Browser: tables and charts"
c: "CSV file"
p: "PDF file"
m: "Mail to a list, on a schedule"
v -> c: "Export CSV"
r -> p
r -> c: "tables"
r -> m
```

Source for this page: Dell white paper "Dell AIOps: A Detailed Review" (H15691). The REST API is read-only and the
paper doesn't describe creating or downloading reports through it. The API calls that were here (create report, poll,
download) and their report types weren't in any Dell document used for this page, so they were removed.

## Custom reports

Reports are built in the UI, in the **Reports** menu:

- **Create/View My Reports** opens the Report Browser, your reporting workspace. Create, view and change reports there.
- **Manage My Reports** lists all reports. Selecting one adds it to the Report Browser.
- A report can contain **tables**, **line charts** and **anomaly charts**.
- Reports can be **scheduled** and emailed to a list of recipients, **duplicated**, **bookmarked** and exported as
  **PDF**.
- Each chart or table can be exported on its own: **Export PDF**, **Export CSV – Base Units** (tables) or
  **Export CSV – Units as Displayed**.

## Quick exports without a report

Most views have an **Export CSV** icon at the top right. Exporting from a multisystem view under **Monitor >
Infrastructure** exports its Health, Inventory, Capacity and Performance data.

## Suggested reports

These are suggestions for your own team, built from the chart and table types above:

| Report | Content | Schedule |
|---|---|---|
| Capacity review | Capacity table and line charts for pools and clusters | Monthly, to the capacity planning list |
| Health review | Systems and their health scores | Weekly, to the storage team |
| Performance review | Line and anomaly charts for key systems | Monthly |
