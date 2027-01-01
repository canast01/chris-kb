---
description: "VxRail LCM failures: request status, Update Advisor Report, release notes and log bundles, from Dell's documentation."
tags:
  - troubleshooting
  - vxrail
search:
  boost: 1.5

---
# VxRail — LCM Failures

<div class="kb-summary">
First checks for VxRail upgrade failures: the failed step and request status, the Update Advisor Report, known issues in the release notes, and a full log bundle for Dell.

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
| Failed step | Task details or `GET /rest/vxm/v1/requests/<id>` |
| Readiness | Update Advisor Report precheck results and KB links |
| Known issues | Release notes for the source and target versions |
| iDRAC users | No user names with spaces (VXP-88950) |
| Escalate | Full log bundle and Dell SR ([LCM Failure Triage](../operations/lcm-failure-triage.md)) |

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
