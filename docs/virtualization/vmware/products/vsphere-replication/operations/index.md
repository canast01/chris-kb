---
tags:
  - operations
  - vmware
  - vsphere-replication
description: "How to manage replication, check every VM, and test recovery safely."
---
# vSphere Replication — Operations

<div class="kb-summary">
How to manage replication, check every VM, and test recovery safely.

*Applies to: vSphere Replication 9.0.x*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="cli-reference/">
  <strong>CLI Reference</strong>
  <span>Supported tools and safe API use.</span>
</a>

<a class="kb-card" href="health-checks/">
  <strong>Health Checks</strong>
  <span>Routine checks, service validation, and status verification.</span>
</a>

<a class="kb-card" href="procedures/">
  <strong>Procedures</strong>
  <span>Day-to-day operational tasks and how-to guides.</span>
</a>

<a class="kb-card" href="install-upgrade/">
  <strong>Install & Upgrade</strong>
  <span>Supported upgrades and the move to 9.1.</span>
</a>

<a class="kb-card" href="backup-restore/">
  <strong>Backup & Restore</strong>
  <span>Why replication isn't a backup, and how to recover safely.</span>
</a>

<a class="kb-card" href="scripts/">
  <strong>Scripts</strong>
  <span>Why the old scripts were removed, and how to automate checks safely.</span>
</a>

  <a class="kb-card" href="faq/"><strong>FAQ</strong><span>Frequently asked questions, common issues, and quick answers for day-to-day operations.</span></a>
</div>

## In one picture

```d2
direction: down

check_every_vm: "Check every VM" {shape: rectangle}
check_its_rpo: "Check its RPO" {shape: rectangle}
keep_separate_backups: "Keep separate backups" {shape: rectangle}
test_a_recovery_plan: "Test a recovery plan" {shape: rectangle}
clean_up: "Clean up" {shape: rectangle}

check_every_vm -> check_its_rpo
check_its_rpo -> keep_separate_backups
keep_separate_backups -> test_a_recovery_plan
test_a_recovery_plan -> clean_up
```

