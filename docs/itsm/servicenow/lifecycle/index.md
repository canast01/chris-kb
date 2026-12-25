---
tags:
  - servicenow
  - lifecycle
description: "System lifecycle procedures: onboarding, environment and upgrade readiness, migration, validation, rollback and decommissioning, each with checks to run."
---
# ServiceNow — Lifecycle Management

<div class="kb-summary">
The life of a server from the first day to the last: take it in, check, upgrade, move, go back, and shut down.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

<div class="kb-grid kb-grid-4">
<a class="kb-card" href="environment-readiness/"><strong>Environment Readiness</strong><span>Is there room, network, backup and an owner before you build?</span></a>
<a class="kb-card" href="system-onboarding/"><strong>System Onboarding</strong><span>Bring a new server into operation: secure, monitored, backed up, recorded.</span></a>
<a class="kb-card" href="upgrade-readiness/"><strong>Upgrade Readiness</strong><span>Check compatibility, order, health and the way back.</span></a>
<a class="kb-card" href="post-upgrade-validation/"><strong>Post-Upgrade Validation</strong><span>Prove that everything works, with commands for Linux, Windows and ESXi.</span></a>
<a class="kb-card" href="migration-procedure/"><strong>Migration Procedure</strong><span>Move a system without losing data.</span></a>
<a class="kb-card" href="rollback-procedure/"><strong>Rollback Procedure</strong><span>Go back without erasing newer data.</span></a>
<a class="kb-card" href="system-decommission/"><strong>System Decommission</strong><span>Shut down in steps, with a waiting time before anything is deleted.</span></a>
</div>

Each step belongs in a [change](../change-management/change-request/index.md), and each ends with an update of the [CMDB](../asset-inventory/cmdb/index.md).
