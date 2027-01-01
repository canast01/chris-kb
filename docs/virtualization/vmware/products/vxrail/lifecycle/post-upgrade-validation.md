---
description: "VxRail post-upgrade validation: version, health, drift, vSAN, recovery bundle and backup, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — Post-Upgrade Validation

<div class="kb-summary">
After a VxRail upgrade: confirm the new version in VxRail Manager, green health and no CVS drift, check vSAN health in vSphere, replace the recovery bundle and take a fresh VxRail Manager backup.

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
n_a: "New version"
n_b: "Health green"
n_c: "No drift"
n_d: "New backup"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

- Dell's release notes list any extra steps for the release you installed.

## Checks

1. VxRail Manager shows the target version (`GET /rest/vxm/v1/system`: `version`).
2. VxRail health is green and all nodes are healthy.
3. No CVS drift (`baseline_drifted` false).
4. vSAN health in vSphere is green.
5. Replace `recoveryBundle.zip` on the primary datastore with the new one, then back up VxRail Manager.

## Verify

- All checks pass and a post-upgrade backup exists
