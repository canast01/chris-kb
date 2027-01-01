---
description: "VxRail 8.0.x operations: health, LCM, backups, log bundles, passwords and node changes, from Dell's documentation."
tags:
  - operations
  - vxrail

---
# VxRail — Operations

<div class="kb-summary">
Running VxRail 8.0.x day to day from Dell's guide: monitor health in the vSphere Client, update with the LCM workflow and Update Advisor Report, back up VxRail Manager, collect log bundles, change passwords, and add or remove nodes.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_h: "Health in\nvSphere Client"
n_u: "LCM + Update\nAdvisor Report"
n_b: "VxRail Manager\nbackup"
n_l: "Log bundles"
n_h -> n_u
n_u -> n_b
n_b -> n_l
```

## Pages

- [Health Checks](health-checks.md), [Procedures](procedures.md), [Backup and Restore](backup-restore.md)
- [Install and Upgrade](install-upgrade.md), [CLI Reference](cli-reference.md), [Scripts](scripts.md), [FAQ](faq.md)
