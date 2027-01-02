---
tags:
  - operations
  - powercli
  - vmware
description: "Safe PowerCLI checks, commands, procedures, exports and updates."
---
# PowerCLI — Operations

<div class="kb-summary">
Safe PowerCLI checks, commands, procedures, exports and updates.

*Applies to: VCF PowerCLI 9.1*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="cli-reference/">
  <strong>CLI Reference</strong>
  <span>Cmdlets for VMs, hosts, clusters, storage, networking, vSAN, and snapshots.</span>
</a>

<a class="kb-card" href="scripts/">
  <strong>Scripts</strong>
  <span>A tested, read-only health check and a VM list.</span>
</a>

<a class="kb-card" href="health-checks/">
  <strong>Health Checks</strong>
  <span>Read-only checks for hosts, HA, VMs, snapshots and datastores.</span>
</a>

<a class="kb-card" href="procedures/">
  <strong>Procedures</strong>
  <span>Safe steps for hosts, VMs, snapshots, storage and tags.</span>
</a>

<a class="kb-card" href="install-upgrade/">
  <strong>Lifecycle</strong>
  <span>PowerCLI version upgrades, module management, and compatibility with vCenter versions.</span>
</a>

<a class="kb-card" href="backup-restore/">
  <strong>Backup & Restore</strong>
  <span>Lists to review, and why they aren't backups.</span>
</a>

  <a class="kb-card" href="faq/"><strong>FAQ</strong><span>Frequently asked questions, common issues, and quick answers for day-to-day operations.</span></a>
</div>

## In one picture

```d2
direction: down

check_health: "Check health" {shape: rectangle}
choose_one_target: "Choose one target" {shape: rectangle}
preview_the_change: "Preview the change" {shape: rectangle}
check_the_result: "Check the result" {shape: rectangle}

check_health -> choose_one_target
choose_one_target -> preview_the_change
preview_the_change -> check_the_result
```

