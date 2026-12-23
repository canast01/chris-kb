---
tags:
  - azure
description: "Microsoft Azure knowledge base: where to start, what to do in an emergency, and pages about architecture, networking, compute, storage, identity, security, monitoring, cost and backup."
---
# Azure

<div class="kb-summary">
Notes for people who run servers, networks and data in Microsoft Azure. Each page starts with the short answer and then shows the commands.

*Applies to: Azure*
</div>

```d2
direction: right

i: "Who?\nEntra ID"
g: "Rules\nGovernance"
n: "Network"
c: "Servers"
s: "Storage"
o: "Watch, back up,\npay"

i -> g -> n
n -> c
n -> s
c -> o
s -> o
```

## Something is wrong right now

| Problem | Go to |
|---|---|
| Several things are broken at once | [Service Health](monitoring/service-health/index.md) |
| Server can't be reached | [Common Issues](troubleshooting/common-issues/index.md) |
| Somebody deleted something | [Activity Log](monitoring/activity-log/index.md), then [Restore](backup-dr/restore-testing/index.md) |
| An account was stolen | [An attack?](security/index.md#an-attack) |
| Costs jump | [Cost Alerts](cost/cost-alerts/index.md) |
| A region has failed | [Failover](backup-dr/failover/index.md) |

## New here?

Read [How It Works](architecture/how-it-works/index.md) first, then follow the [Learning Path](learning-path/index.md). What ends soon at Microsoft is in the [Release Notes](release-notes.md).

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="architecture/"><strong>Architecture</strong><span>Overview, components, integrations, and standards.</span></a>
<a class="kb-card" href="deploy/"><strong>Deploy</strong><span>Subscription setup, Management Groups, landing zone, and initial workload deployment.</span></a>
<a class="kb-card" href="identity/"><strong>Identity</strong><span>Entra ID, RBAC, PIM, Conditional Access, service principals, and managed identities.</span></a>
<a class="kb-card" href="networking/"><strong>Networking</strong><span>VNet, subnets, NSG, route tables, ExpressRoute, VPN Gateway, and Virtual WAN.</span></a>
<a class="kb-card" href="compute/"><strong>Compute</strong><span>VMs, VMSS, AKS, App Service, Functions, and instance sizing.</span></a>
<a class="kb-card" href="storage/"><strong>Storage</strong><span>Blob, Managed Disks, Azure Files, ADLS Gen2 — lifecycle, tiers, and access control.</span></a>
<a class="kb-card" href="security/"><strong>Security</strong><span>Defender for Cloud, Sentinel, Key Vault, Policy, and compliance scanning.</span></a>
<a class="kb-card" href="monitoring/"><strong>Monitoring</strong><span>Azure Monitor, Log Analytics, Application Insights, and alert rules.</span></a>
<a class="kb-card" href="governance/"><strong>Governance</strong><span>Management Groups, Azure Policy, and compliance frameworks.</span></a>
<a class="kb-card" href="cost/"><strong>Cost</strong><span>Cost Management, budgets, reserved instances, savings plans, and rightsizing.</span></a>
<a class="kb-card" href="backup-dr/"><strong>Backup & DR</strong><span>Azure Backup, Site Recovery, cross-region replication, and restore procedures.</span></a>
<a class="kb-card" href="operations/"><strong>Operations</strong><span>Health checks, procedures, lifecycle, and operational runbooks.</span></a>
<a class="kb-card" href="cli-reference/"><strong>CLI Reference</strong><span>az CLI and Azure PowerShell command reference with syntax and common patterns.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Common issues, diagnostics, and escalation.</span></a>

</div>

## Sources

- [Azure documentation](https://learn.microsoft.com/azure/)

## See also

- [AWS](../aws/index.md)
