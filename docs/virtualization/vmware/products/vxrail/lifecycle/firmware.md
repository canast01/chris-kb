---
description: "VxRail firmware updates: included in LCM packages, CVS validation and release notes, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — Firmware Updates

<div class="kb-summary">
Firmware on VxRail nodes is part of each VxRail release's package (for example BIOS and iDRAC) and is updated by the VxRail LCM workflow with ESXi, vCenter and vSAN, so the cluster stays in its validated state.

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
n_a: "Release package:\nBIOS, iDRAC, ESXi..."
n_b: "LCM upgrade"
n_c: "Validated state"
n_a -> n_b
n_b -> n_c
```

- Check the release notes for the firmware versions in your target release.

## How It Works

1. Each VxRail release lists its package software, including node firmware such as BIOS and iDRAC.
2. The LCM workflow updates them together ([Install and Upgrade](../operations/install-upgrade.md)).
3. Continuously Validated State reports drift if a component no longer matches the validated set.
4. Firmware for replaced parts follows the SolVe Online procedure for that part.

## Verify

- No CVS drift, and firmware matches the release notes
