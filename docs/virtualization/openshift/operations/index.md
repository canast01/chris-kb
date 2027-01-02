---
tags:
  - operations
description: "How to check, maintain, update and back up an OpenShift cluster."
---
# OpenShift — Operations

<div class="kb-summary">
How to check, maintain, update and back up an OpenShift cluster.

*Applies to: OpenShift Container Platform 4.22*
</div>

<div class="kb-grid">
  <a class="kb-card" href="cli-reference/">
    <span class="kb-card-title">CLI Reference</span>
    <span class="kb-card-desc">oc get, describe, logs, exec, adm, debug, and common flags</span>
  </a>
  <a class="kb-card" href="health-checks/">
    <span class="kb-card-title">Health Checks</span>
    <span class="kb-card-desc">Read-only checks for operators, nodes, pools, etcd and CSRs</span>
  </a>
  <a class="kb-card" href="procedures/">
    <span class="kb-card-title">Procedures</span>
    <span class="kb-card-desc">Node maintenance, scaling, certificate requests and pull secrets</span>
  </a>
  <a class="kb-card" href="scripts/">
    <span class="kb-card-title">Scripts</span>
    <span class="kb-card-desc">A tested, read-only health check and safe alternatives</span>
  </a>
  <a class="kb-card" href="install-upgrade/">
    <span class="kb-card-title">Install & Upgrade</span>
    <span class="kb-card-desc">Update risks, channels, steps, and what to do if an update fails</span>
  </a>
  <a class="kb-card" href="backup-restore/">
    <span class="kb-card-title">Backup & Restore</span>
    <span class="kb-card-desc">etcd and app backups, and choosing a recovery guide</span>
  </a>
  <a class="kb-card" href="faq/">
    <span class="kb-card-title">FAQ</span>
    <span class="kb-card-desc">Frequently asked questions, common issues, and quick answers for day-to-day operations.</span>
  </a>
</div>

## In one picture

```d2
direction: down

check_health: "Check health" {shape: rectangle}
back_up: "Back up" {shape: rectangle}
make_approved_changes: "Make approved changes" {shape: rectangle}
update: "Update" {shape: rectangle}
check_again: "Check again" {shape: rectangle}

check_health -> back_up
back_up -> make_approved_changes
make_approved_changes -> update
update -> check_again
```

