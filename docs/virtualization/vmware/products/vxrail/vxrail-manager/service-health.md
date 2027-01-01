---
description: "VxRail Manager service health: UI, API, logs and VM restore, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — VxRail Manager Service Health

<div class="kb-summary">
Checking VxRail Manager service health: the VxRail views load in the vSphere Client, the /system API answers with health and connection flags, and log bundles show service errors; restore the VxRail Manager VM from backup if needed.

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
n_a: "VxRail views load"
n_b: "GET /system answers"
n_c: "Log bundle\nif not"
n_a -> n_b
n_b -> n_c
```

- When a management account password expires, VxRail Manager mutes health monitoring until it's updated.

## Check

1. The VxRail views in the vSphere Client load without errors.
2. `GET /rest/vxm/v1/system` answers with `health`, `vc_connected` and `network_connected`.
3. If not, collect a VxRail Manager log bundle and open a Dell service request.
4. Dell's guide has a procedure to restore the VxRail Manager VM from its file-based backup.

## Verify

- UI and API respond, and health is green
