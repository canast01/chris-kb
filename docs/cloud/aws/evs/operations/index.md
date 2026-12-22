---
tags:
  - aws
  - operations
  - vmware
description: "Overview of the Amazon EVS operations pages, with a calendar of daily, weekly, monthly and yearly tasks."
---
# Amazon EVS: Operations

<div class="kb-summary">
Daily and yearly tasks in an EVS environment. AWS looks after the hardware. Everything from ESX up is your work.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

d: "Daily\nstatus, events,\nbackups"
w: "Weekly\nspace, routes"
m: "Monthly\npatches, quotas"
y: "Yearly\nrestore test,\nlicences"

d -> w -> m -> y
```

| How often | Task | Page |
|---|---|---|
| Daily | Status, hosts, planned maintenance, backups | [Health checks](health-checks.md) |
| Weekly | vSAN space, missing routes | [Scripts](scripts.md) |
| Monthly | New patches, quotas for one spare host | [Updates and upgrades](install-upgrade.md) |
| Every quarter | Restore a VM as a test | [Backup and restore](backup-restore.md) |
| Yearly | VCF subscription, support plan, emergency accounts | [Procedures](procedures.md) |

<div class="kb-grid">
  <a class="kb-card" href="health-checks/">
    <span class="kb-card-title">Health checks</span>
    <span class="kb-card-desc">One routine for every day, and alerts</span>
  </a>
  <a class="kb-card" href="procedures/">
    <span class="kb-card-title">Procedures</span>
    <span class="kb-card-desc">Hosts, passwords, connectors, networks</span>
  </a>
  <a class="kb-card" href="install-upgrade/">
    <span class="kb-card-title">Updates and upgrades</span>
    <span class="kb-card-desc">Order, add-on, checks before and after</span>
  </a>
  <a class="kb-card" href="backup-restore/">
    <span class="kb-card-title">Backup and restore</span>
    <span class="kb-card-desc">Appliances, VMs, another zone</span>
  </a>
  <a class="kb-card" href="cli-reference/">
    <span class="kb-card-title">Commands</span>
    <span class="kb-card-desc">aws evs, PowerCLI, esxcli</span>
  </a>
  <a class="kb-card" href="scripts/">
    <span class="kb-card-title">Scripts</span>
    <span class="kb-card-desc">Daily report, missing routes, vSAN</span>
  </a>
  <a class="kb-card" href="faq/">
    <span class="kb-card-title">Questions</span>
    <span class="kb-card-desc">Short answers</span>
  </a>
</div>
