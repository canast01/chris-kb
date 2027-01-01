---
description: "VxRail Manager logs: log bundles, CLI and API collection and PostgreSQL logging, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — VxRail Manager Logs

<div class="kb-summary">
Logs for VxRail Manager: collect them as log bundles (VxRail Manager only, or full) from the UI, the CLI (/mystic/generateLogBundle) or the API; you can also send PostgreSQL logs to the system log.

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
n_a: "UI, CLI or API"
n_b: "VxRail Manager\nlog bundle"
n_c: "Dell SR"
n_a -> n_b
n_b -> n_c
```

- Dell support works from log bundles; collect one before changing anything.

## Collect

| Way | How |
|---|---|
| UI | VxRail Manager log bundle collection |
| CLI | As mystic, `su root`, `/mystic/generateLogBundle` (output in `/tmp/mystic/dc/`) |
| API | `POST /rest/vxm/v1/support/logs` |

Dell's guide also explains how to send PostgreSQL logs to the system log.

## Verify

- The bundle file exists and is attached to the service request
