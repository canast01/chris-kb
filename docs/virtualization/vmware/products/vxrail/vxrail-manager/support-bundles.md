---
description: "VxRail support bundles: types, collection by UI, CLI and API, and clean-up, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — VxRail Manager Support Bundles

<div class="kb-summary">
VxRail log bundles from VxRail Manager: full or by type (VxRail Manager, vCenter, ESXi, iDRAC, platform, connectivity), by node or component, plus witness and satellite node bundles; delete old bundles afterwards.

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
n_a: "Pick type,\nnodes"
n_b: "Collect"
n_c: "Download,\nattach to SR"
n_d: "Delete old"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

- A full bundle can take a long time.

## Bundle Types

Full; VxRail Manager; vCenter; ESXi; iDRAC; platform; connectivity; by node; by component; witness; satellite node.

## Collect

- In VxRail Manager, choose the bundle type, nodes or components.
- CLI: `/mystic/generateLogBundle` as root (types vxm, vcenter, esxi, idrac, platform).
- API: `POST /rest/vxm/v1/support/logs`.
- Delete bundles you no longer need from VxRail Manager.

## Verify

- The bundle downloads and opens
