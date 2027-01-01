---
description: "VxRail maintenance windows: pre-checks, backups, sequential reboot, cluster shutdown and validation, from Dell's documentation."
tags:
  - operations
  - vxrail

---
# VxRail — Maintenance Windows

<div class="kb-summary">
Planning VxRail maintenance: check health and capacity first, back up VxRail Manager and vCenter, use VxRail Manager for node reboots and shutdowns (sequential reboot, cluster shutdown), and validate afterwards.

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
n_a: "Health,\ncapacity"
n_b: "Backups"
n_c: "Change via\nVxRail Manager"
n_d: "Validate"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

- Cluster shutdown isn't available when a customer-managed vCenter runs on the cluster; shut down manually then.

## Plan

1. Confirm health is green and the cluster can lose a node's capacity.
2. Back up VxRail Manager and vCenter.
3. Use VxRail Manager's tools: **Reboot VxRail nodes sequentially**, cluster shutdown, LCM.
4. Generate SolVe Online procedures for hardware work.
5. Validate health afterwards ([Post-Change Validation](post-change-validation.md)).

## Verify

- Health green and all nodes back in the cluster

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
