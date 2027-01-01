---
description: "VxRail 8.0.x diagnostics: log bundle types and how to collect them, from Dell's documentation."
tags:
  - troubleshooting
  - vmware
  - vxrail
search:
  boost: 1.5

---
# VxRail — Diagnostics

<div class="kb-summary">
Collecting diagnostics for VxRail 8.0.x from Dell's guide: log bundles from VxRail Manager (full, or by component: VxRail Manager, vCenter, ESXi, iDRAC, platform, connectivity, witness, satellite) through the UI, /mystic/generateLogBundle or the API.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page used commands that aren't in Dell's documents; they've been removed. A full
bundle can take a long time.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "UI, CLI or API"
n_b: "Log bundle"
n_c: "/tmp/mystic/dc/"
n_d: "Attach to SR"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## From the CLI

Log in to VxRail Manager as `mystic`, `su root`, then:

```bash
/mystic/generateLogBundle
```

```text title="Example output (from Dell's guide)"
Start to collect log bundle.
types: vxm,vcenter,esxi,idrac,platform
Collect log bundle successfully.
Please find the generated log bundle here:
/tmp/mystic/dc/VxRail_Support_Bundle_<id>_<date>.zip
```

## Bundle Types

Full, VxRail Manager, vCenter, ESXi, iDRAC, platform, connectivity, by node, by component, witness and satellite node
bundles can be collected from VxRail Manager. Delete old bundles from VxRail Manager when they're no longer needed. The
API equivalent is `POST /rest/vxm/v1/support/logs`.

---

## See also

- [VxRail — Common Issues](../common-issues/)
- [VxRail — Escalation](../escalation/)
