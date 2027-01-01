---
description: "VxRail disk replacement and addition: SolVe procedure, vSAN object health, one drive at a time, ESA limits, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — Disk Replacement

<div class="kb-summary">
Replacing or adding VxRail drives following Dell's guide: generate the SolVe Online procedure, check vSAN object health, then use VxRail Manager's automated workflow one drive at a time; vSAN ESA has no automated disk workflow.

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
n_a: "SolVe procedure"
n_b: "vSAN object\nhealth OK"
n_c: "VxRail Manager\nreplace workflow"
n_d: "Verify health"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

- Dell says to generate a SolVe Online for VxRail procedure before replacing hardware; without it there's a risk of data loss.
- Read Dell's KBs on confirming vSAN object health before replacing a disk, and on the SAS3 to SAS4 drive transition.

## Replace or Add a Drive

1. In VxRail Manager, start the drive replace (or add) workflow and follow it. Don't use vCenter or other tools with the
   automated workflow.
2. Replace or add **one** hard drive or SSD at a time, with no other devices, in the exact slot VxRail Manager shows.
3. A replacement can be larger than the drive it replaces.
4. vSAN ESA: there's no automated replace or add workflow; contact Dell Support.

## Verify

- VxRail Manager shows the drive healthy and vSAN object health is green
