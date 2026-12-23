---
tags:
  - azure
  - operations
description: "Azure operations: a calendar of daily, weekly, monthly and yearly work, with links to procedures, checks and scripts."
---
# Azure — Operations

<div class="kb-summary">
What to do every day, every week and every month, and where to find the commands for it.

*Applies to: Azure*
</div>

```d2
direction: right

d: "Daily:\nalerts, backup"
w: "Weekly:\nAdvisor, costs"
m: "Monthly:\nupdates, restore test"
y: "Yearly:\nfailover, rights"

d -> w -> m -> y
```

## Calendar

| When | What | Page |
|---|---|---|
| Daily | Service Health, alerts, failed backups | [Health Checks](health-checks/index.md) |
| Weekly | Advisor, costs, end dates of secrets | [Scripts](scripts/index.md) |
| Monthly | Updates, restore a file as a test | [Install & Upgrade](install-upgrade/index.md) |
| Every 3 months | Check who has rights | [Azure RBAC](../identity/rbac/index.md) |
| Yearly | Practice a failover, test the emergency accounts | [Failover](../backup-dr/failover/index.md) |

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="procedures/">
  <strong>Procedures</strong>
  <span>Step-by-step operational procedures and runbooks.</span>
</a>

<a class="kb-card" href="health-checks/">
  <strong>Health Checks</strong>
  <span>Proactive Azure health monitoring and validation routines.</span>
</a>

<a class="kb-card" href="install-upgrade/">
  <strong>Install & Upgrade</strong>
  <span>Azure service deployment and version management procedures.</span>
</a>

<a class="kb-card" href="backup-restore/">
  <strong>Backup & Restore</strong>
  <span>Azure Backup jobs, RSV restore, and snapshot recovery.</span>
</a>

<a class="kb-card" href="cli-reference/">
  <strong>CLI Reference</strong>
  <span>Azure CLI command reference for day-to-day operations.</span>
</a>

<a class="kb-card" href="scripts/">
  <strong>Scripts</strong>
  <span>Automation scripts for common operational tasks.</span>
</a>

  <a class="kb-card" href="faq/"><strong>FAQ</strong><span>Frequently asked questions, common issues, and quick answers for day-to-day operations.</span></a>
</div>

## Sources

- [Operational excellence](https://learn.microsoft.com/azure/well-architected/operational-excellence/)

## See also

- [Azure — Troubleshooting](../troubleshooting/index.md)
- [Azure — Release Notes](../release-notes.md)
