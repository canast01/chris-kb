---
tags:
  - vxrail
description: "VxRail lifecycle: plan an update, check the cluster, choose the bundle, start the update and check the result."
---
# VxRail Lifecycle

<div class="kb-summary">
Update a VxRail cluster, from the plan to the last check.

*Applies to: Dell VxRail 8.0*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="upgrade-planning/">
  <strong>1. Plan</strong>
  <span>Versions, time and people.</span>
</a>

<a class="kb-card" href="pre-checks/">
  <strong>2. Check before</strong>
  <span>Cluster, vSAN, hardware and backup.</span>
</a>

<a class="kb-card" href="bundle-management/">
  <strong>3. Get the bundle</strong>
  <span>With or without an internet connection.</span>
</a>

<a class="kb-card" href="firmware/">
  <strong>4. Firmware</strong>
  <span>It is part of the bundle.</span>
</a>

<a class="kb-card" href="post-upgrade-validation/">
  <strong>5. Check after</strong>
  <span>Version, health and backup.</span>
</a>

<a class="kb-card" href="rollback-planning/">
  <strong>Replace a Node</strong>
  <span>Checklist for a node replacement.</span>
</a>

</div>

## One rule

**Update only with VxRail Manager.** It updates vCenter, the hosts and the firmware together, in versions that were tested together. If you update ESX or a driver by hand, the cluster no longer matches a tested version.

**There is no simple way back** after an update has started. The backup and the health check before are your safety.
