---
description: "VxRail Manager lifecycle jobs: request IDs, progress tracking and the LCM workflow, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — VxRail Manager Lifecycle Jobs

<div class="kb-summary">
VxRail Manager lifecycle jobs: upgrades, node additions and removals, log bundles and shutdowns run as tracked requests; follow them in the vSphere Client tasks or poll /rest/vxm/v1/requests/<id>.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page were an unfinished template with empty command tables; it's been rewritten.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Start job"
n_b: "Request ID"
n_c: "Poll /requests/id"
n_d: "Completed\nor failed"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

- Back up VxRail Manager before major jobs ([Backup and Restore](../operations/backup-restore.md)).

## Track Jobs

1. Long-running API calls (`/lcm/upgrade`, `/support/logs`, `/cluster/remove-host`, `/system/initialize`) return a
   request ID.
2. Poll `GET /rest/vxm/v1/requests/<id>` until it finishes, or watch the task in the vSphere Client.
3. For upgrades, the LCM workflow is plan, remediate, run, validate ([Install and Upgrade](../operations/install-upgrade.md)).

## Verify

- The request shows completed, and health is green afterwards
