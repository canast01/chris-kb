---
description: "VxRail host alerts: node health views, API status and hardware replacement, from Dell's documentation."
tags:
  - troubleshooting
  - vxrail
search:
  boost: 1.5

---
# VxRail — Host Alerts

<div class="kb-summary">
First checks for VxRail host alerts: the node's health and events in VxRail Manager, drives, power supplies and NICs, the /hosts API status, and SolVe Online for any hardware replacement.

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
n_s: "Alert"
n_c: "First check"
n_f: "Fix or\nDell SR"
n_s -> n_c
n_c -> n_f
```

- Collect a log bundle before changing anything, if the issue may need Dell support.

## First Checks

| Check | Detail |
|---|---|
| Node health and events | VxRail physical views in the vSphere Client |
| API | `GET /rest/vxm/v1/hosts`: `health`, `operational_status`, `power_status` |
| Drives | `disk_state` and `write_endurance_status`; replace one drive at a time with VxRail Manager |
| Power and NICs | Power supply and NIC status views |
| Hardware fault | Open a Dell SR and generate the SolVe procedure |

## Verify

- The alert clears and VxRail health is green

---

## See also

- [VxRail — Common Issues](../common-issues/)
- [VxRail — Diagnostics](diagnostics.md)
- [VxRail — Escalation](escalation.md)
- [VxRail Troubleshooting](index.md)
- [VxRail — Architecture](../../architecture/)
- [VxRail — Deploy](../../deploy/)
- [VxRail Operations](../../operations/)
- [VxRail Security](../../security/)
