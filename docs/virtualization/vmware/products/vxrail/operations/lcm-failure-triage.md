---
description: "VxRail LCM failure triage: failed step, Update Advisor Report, release notes, log bundle and Dell support, from Dell's documentation."
tags:
  - operations
  - vxrail

---
# VxRail — LCM Failure Triage

<div class="kb-summary">
Triage a failed VxRail upgrade: read the failed step and the Update Advisor Report, check health and known issues for the release, collect a full log bundle, and open a Dell service request before retrying.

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
n_a: "Failed step"
n_b: "Advisor Report,\nrelease notes"
n_c: "Log bundle"
n_d: "Dell SR"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

- Don't change components by hand outside LCM; Continuously Validated State reports that as drift.

## Steps

1. Note the failed step and error from the task or `GET /rest/vxm/v1/requests/<id>`.
2. Re-read the Update Advisor Report's precheck results and KB links.
3. Check the release notes' known and fixed issues (for example VXP-88950: an iDRAC user name with a space breaks the
   upgrade to 8.0.320).
4. Collect a full log bundle and open a Dell service request.

## Verify

- Dell confirms the fix before the upgrade is retried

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
