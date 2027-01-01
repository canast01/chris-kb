---
description: "VxRail firmware inventory: API host details, CVS drift and LCM-managed firmware, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — Firmware Inventory

<div class="kb-summary">
Checking VxRail firmware: the VxRail API's /hosts call lists each node's BIOS, BMC, disk, HBA and NIC firmware; Continuously Validated State reports drift from the validated versions, and LCM updates firmware with the rest of the stack.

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
n_a: "GET /rest/vxm/v1/hosts"
n_b: "BIOS, BMC, disk,\nNIC firmware"
n_c: "Compare with\nrelease notes"
n_a -> n_b
n_b -> n_c
```

- Each VxRail release's package software lists node firmware (for example BIOS and iDRAC) along with ESXi and vCenter,
  and VxRail LCM updates them together.

## Check Firmware

1. `GET /rest/vxm/v1/hosts` returns, per node, `bios_revision`, `bmc_revision`, disk `firmware_revision`, HBA and NIC
   firmware ([Scripts](../operations/scripts.md) shows how to call it).
2. Compare with the versions in the release notes for your VxRail version.
3. Continuously Validated State shows any drift from the validated baseline (`baseline_drifted` in `/system`).

## Verify

- No drift reported, and versions match the release notes
