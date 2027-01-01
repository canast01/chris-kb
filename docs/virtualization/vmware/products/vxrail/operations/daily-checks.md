---
description: "VxRail daily checks: health, events, connectivity, passwords, drift and backups, from Dell's documentation."
tags:
  - operations
  - vxrail

---
# VxRail — Daily Checks

<div class="kb-summary">
A short daily VxRail check from Dell's guidance: VxRail health and events in the vSphere Client, service connectivity heartbeat, password expiry alerts, CVS drift and upgrade readiness, and a recent VxRail Manager backup.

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
n_a: "Health, events"
n_b: "Heartbeat"
n_c: "Password alerts"
n_d: "Backup"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

- See [Health Checks](../operations/health-checks.md) for the full routine with API calls.

## Checklist

1. VxRail health, status and events: no critical items.
2. **VxRail > Support**: recent connectivity heartbeat.
3. No password expiry alerts (health monitoring is muted when management accounts expire).
4. No CVS drift; upgrade readiness not red.
5. The scheduled VxRail Manager backup ran.

## Verify

- All five checks pass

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
