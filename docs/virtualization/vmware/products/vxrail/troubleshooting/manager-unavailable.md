---
description: "VxRail Manager unavailable: VM, plug-in, API, passwords and restore, from Dell's documentation."
tags:
  - troubleshooting
  - vxrail
search:
  boost: 1.5

---
# VxRail — VxRail Manager Unavailable

<div class="kb-summary">
First checks when VxRail Manager isn't available: the VM is powered on and reachable, the plug-in loads in the vSphere Client, the /system API answers, management passwords haven't expired, and the VM can be restored from backup.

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
| VM | VxRail Manager VM powered on; open its console from vCenter |
| Plug-in | VxRail views load in the vSphere Client |
| API | `GET /rest/vxm/v1/system` answers |
| Passwords | Expired management accounts mute monitoring |
| Restore | Dell's guide restores the VxRail Manager VM from its file-based backup |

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
