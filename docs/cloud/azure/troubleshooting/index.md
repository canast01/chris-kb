---
tags:
  - azure
  - troubleshooting
description: "Azure troubleshooting in the right order: Service Health, activity log, resource health, and then the page for your symptom."
---
# Azure — Troubleshooting

<div class="kb-summary">
Before you search at your own place: is Azure itself all right? Then look at what changed last.

*Applies to: Azure*
</div>

```d2
direction: right

h: "1. Service Health:\nis it Microsoft?"
a: "2. Activity log:\nwhat changed?"
r: "3. Resource health:\nis it this resource?"
s: "4. Symptom page"

h -> a -> r -> s
```

## The first five minutes

| Step | Where |
|---|---|
| 1. Problem at Microsoft? | [Service Health](../monitoring/service-health/index.md), and `https://azure.status.microsoft` if the portal doesn't open |
| 2. What was changed just before? | [Activity Log](../monitoring/activity-log/index.md) |
| 3. Is the resource itself healthy? | At the resource: **Help** → **Resource health** |
| 4. What does Azure suggest? | At the resource: **Diagnose and solve problems** |

Most failures come after a change. So step 2 finds more than all others.

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="common-issues/">
  <strong>Common Issues</strong>
  <span>Known problems, symptoms, and resolution steps.</span>
</a>

<a class="kb-card" href="diagnostics/">
  <strong>Diagnostics</strong>
  <span>Diagnostic commands, log locations, and data collection.</span>
</a>

<a class="kb-card" href="escalation/">
  <strong>Escalation</strong>
  <span>When and how to escalate to Microsoft Support with the right data.</span>
</a>

</div>

## Error messages

A table with codes and what to do is in [Known Issues and Error Codes](known-issues.md).

## Sources

- [Troubleshooting](https://learn.microsoft.com/troubleshoot/azure/)

## See also

- [Azure — Health Checks](../operations/health-checks/index.md)
- [Azure Network Watcher](../networking/network-watcher/index.md)
