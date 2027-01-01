---
description: "VxRail support case preparation: serial number, version, timeline, log bundles, from Dell's documentation."
tags:
  - operations
  - vxrail

---
# VxRail — Support Case Preparation

<div class="kb-summary">
Preparing a Dell VxRail service request: serial number and version from VxRail Manager, a clear timeline, alerts and failed tasks, the Update Advisor Report for upgrade issues, and the right log bundle.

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
n_a: "Serial, version"
n_b: "Timeline,\nalerts"
n_c: "Log bundle"
n_d: "Open SR"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

- Link your Dell Support account in **VxRail > Support**.

## Gather

| Item | Where |
|---|---|
| Serial number | VxRail Manager, or the node label |
| VxRail version | VxRail Manager, or `GET /rest/vxm/v1/system` |
| Timeline and alerts | VxRail events, vCenter tasks |
| Upgrade details | Update Advisor Report export |
| Logs | Full or targeted log bundle ([Support Bundles](../vxrail-manager/support-bundles.md)) |

## Verify

- The SR has the serial number, version and bundle attached

---

## See also

- [VxRail — Backup & Restore](backup-restore.md)
- [VxRail — CLI Reference](cli-reference.md)
- [VxRail Cluster Expansion](cluster-expansion.md)
- [VxRail Operations](index.md)
- [VxRail — Architecture](../../architecture/)
- [VxRail — Deploy](../../deploy/)
- [VxRail Security](../../security/)
- [VxRail Troubleshooting](../../troubleshooting/)
