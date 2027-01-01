---
description: "VxRail support bundle failures: smaller bundles, CLI and API, clean-up and known issues, from Dell's documentation."
tags:
  - troubleshooting
  - vxrail
search:
  boost: 1.5

---
# VxRail — Support Bundle Failures

<div class="kb-summary">
First checks when a VxRail log bundle fails: try a smaller bundle by node or component, use the CLI (/mystic/generateLogBundle) or API instead of the UI, delete old bundles, and check the release notes for bundle issues in your version.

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
| Narrow it | Collect by node or component instead of a full bundle |
| Other route | CLI `/mystic/generateLogBundle` as root, or `POST /rest/vxm/v1/support/logs` |
| Space | Delete old bundles from VxRail Manager |
| Known issues | Release notes (for example VXP-88912, a GenerateLogBundle.py failure introduced in 8.0.321 and fixed in 8.0.330) |
| Still failing | Open a Dell SR with the error text |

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
