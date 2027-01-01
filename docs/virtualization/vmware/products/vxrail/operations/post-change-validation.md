---
description: "VxRail post-change validation: health, hosts, drift, vSAN, connectivity and backup, from Dell's documentation."
tags:
  - operations
  - vxrail

---
# VxRail — Post-Change Validation

<div class="kb-summary">
After any VxRail change: VxRail health green, all hosts healthy in the API, no CVS drift, vSAN health green, connectivity heartbeat recent, and a fresh VxRail Manager backup after major changes.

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
n_a: "Health"
n_b: "Hosts"
n_c: "Drift"
n_d: "vSAN"
n_e: "Backup"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

- Compare with the state you recorded before the change.

## Checks

1. VxRail health, status and events.
2. `GET /rest/vxm/v1/hosts`: every node healthy.
3. `GET /rest/vxm/v1/system`: `baseline_drifted` false, connections true.
4. vSAN health in vSphere.
5. Back up VxRail Manager after major changes.

## Verify

- No new alerts compared with before the change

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
