---
tags:
  - operations
description: "Step-by-step runbooks for VMware incidents, planned work and regular checks."
---
# Virtualization Runbooks

<div class="kb-summary">
Step-by-step runbooks for incidents, planned work and regular checks.

*Applies to: vSphere 7.x / 8.x*
</div>

## When something is broken

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="incident-response/">
  <strong>Incident Response</strong>
  <span>First steps in any incident.</span>
</a>

<a class="kb-card" href="vcenter-outage/">
  <strong>vCenter Outage</strong>
  <span>vCenter is down. What still works, and how to bring it back.</span>
</a>

<a class="kb-card" href="host-failure/">
  <strong>ESXi Host Failure</strong>
  <span>A host is down or not responding.</span>
</a>

<a class="kb-card" href="vsan-degraded-objects/">
  <strong>vSAN Degraded Objects</strong>
  <span>vSAN has lost a copy of some data.</span>
</a>

<a class="kb-card" href="backup-failure/">
  <strong>Backup Failure</strong>
  <span>A VM backup failed or didn't run.</span>
</a>

<a class="kb-card" href="evidence-collection/">
  <strong>Evidence Collection</strong>
  <span>Logs and facts for a support case.</span>
</a>

<a class="kb-card" href="rca-template/">
  <strong>RCA Template</strong>
  <span>Write down the cause after an incident.</span>
</a>
</div>

## Planned work

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="maintenance-window/">
  <strong>Maintenance Window</strong>
  <span>Checklist before, during and after.</span>
</a>

<a class="kb-card" href="esxi-host-maintenance/">
  <strong>ESXi Host Maintenance</strong>
  <span>Maintenance mode, with the vSAN options.</span>
</a>

<a class="kb-card" href="host-evacuation/">
  <strong>Host Evacuation</strong>
  <span>Move all VMs off a host.</span>
</a>

<a class="kb-card" href="certificate-renewal-planning/">
  <strong>Certificate Renewal Planning</strong>
  <span>What expires, and who uses it.</span>
</a>

<a class="kb-card" href="certificate-rotation/">
  <strong>Certificate Rotation</strong>
  <span>Renew vCenter and host certificates.</span>
</a>

<a class="kb-card" href="vcenter-backup/">
  <strong>vCenter Backup</strong>
  <span>Back up vCenter, and restore it.</span>
</a>

<a class="kb-card" href="vm-snapshot/">
  <strong>VM Snapshot</strong>
  <span>Take, go back, remove.</span>
</a>
</div>

## Checks and regular work

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="network-validation/">
  <strong>Network Validation</strong>
  <span>From the cable up to the VM.</span>
</a>

<a class="kb-card" href="storage-path-validation/">
  <strong>Storage Path Validation</strong>
  <span>Does every host have all its paths?</span>
</a>

<a class="kb-card" href="vsan-capacity-check/">
  <strong>vSAN Capacity Review</strong>
  <span>How full, and how long will it last?</span>
</a>

<a class="kb-card" href="snapshot-cleanup/">
  <strong>VM Snapshot Cleanup</strong>
  <span>Find and remove old snapshots.</span>
</a>

<a class="kb-card" href="vm-lifecycle/">
  <strong>VM Lifecycle</strong>
  <span>Request, build, review and retire VMs.</span>
</a>
</div>
