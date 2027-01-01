---
description: "VxRail node health: VxRail Manager physical views and the hosts API, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — Node Health

<div class="kb-summary">
Checking VxRail node health: VxRail Manager's physical views (health, events, drives, nodes, power supplies, NICs), the /hosts API with health and operational status, and the Update Advisor Report before changes.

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
n_a: "VxRail physical\nhealth views"
n_b: "GET /hosts:\nhealth, status"
n_c: "Events"
n_a -> n_b
n_b -> n_c
```

- Most default passwords expire after 90 days; an expired management account mutes health monitoring.

## Check Nodes

1. In the vSphere Client, VxRail's physical views: health, status and events; drives; nodes; power supplies; NICs.
2. `GET /rest/vxm/v1/hosts`: `health`, `operational_status`, `power_status`, and each disk's `disk_state` and
   `write_endurance_status`.
3. Investigate any node that isn't healthy before maintenance or upgrades.

## Verify

- Every node healthy and powered on, with no drive warnings
