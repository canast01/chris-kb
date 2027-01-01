---
description: "VxRail vSAN alerts: vSAN health, drives, object health and Dell procedures, from Dell's documentation."
tags:
  - troubleshooting
  - vsan
  - vsphere-8
  - vxrail
search:
  boost: 1.5

---
# VxRail — vSAN Alerts

<div class="kb-summary">
First checks for vSAN alerts on VxRail: vSAN health in vSphere, drive health in VxRail Manager, object health before any disk replacement, and Dell's KBs and SolVe procedures for drive work.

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
| vSAN health | vSAN health checks in the vSphere Client |
| Drives | VxRail drive views; `disk_state` in `/hosts` |
| Before replacing a disk | Confirm vSAN object health (Dell KB) |
| Replacement | VxRail Manager workflow, one drive at a time; ESA has no automated workflow |
| Policy | Default vSAN policy tolerates one failure |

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
