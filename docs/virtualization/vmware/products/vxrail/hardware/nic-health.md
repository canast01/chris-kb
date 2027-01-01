---
description: "VxRail NIC health: VxRail Manager NIC status, API link details and VDS checks, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — NIC Health

<div class="kb-summary">
Checking VxRail NIC health: VxRail Manager's physical views show NIC status, the VxRail API lists each node's NICs with link status and speed, and vSphere shows distributed switch and uplink health.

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
n_a: "VxRail Manager\nNIC status"
n_b: "API: link_status,\nlink_speed"
n_c: "VDS uplinks"
n_a -> n_b
n_b -> n_c
```

- One network port on a node can fail without affecting the node (VxRail's default failover).

## Check NICs

1. In the vSphere Client, VxRail's physical health views show NIC status per node.
2. `GET /rest/vxm/v1/hosts` lists each NIC with `link_status`, `link_speed` and `max_capable_speed`.
3. In vSphere, check the distributed switch health and uplinks; Dell's guide has VDS and LAG verification steps.
4. Reset vSphere network uplink redundancy alarms after fixing a link (Dell's guide covers this).

## Verify

- All NICs up at the expected speed, and VDS health green
