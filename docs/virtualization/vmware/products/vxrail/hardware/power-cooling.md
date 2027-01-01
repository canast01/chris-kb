---
description: "VxRail power and cooling: power supply status, hardware events, iDRAC and SolVe replacements, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — Power and Cooling

<div class="kb-summary">
Checking VxRail power and cooling: VxRail Manager's physical health views include power supply status and hardware events; iDRAC holds detailed sensor data; replacements follow Dell's SolVe procedures.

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
n_a: "VxRail Manager:\npower supplies"
n_b: "Hardware events"
n_c: "iDRAC detail"
n_d: "SolVe procedure"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

- Dell says to generate a SolVe Online for VxRail procedure before replacing hardware; without it there's a risk of data loss.

## Check

1. In the vSphere Client, VxRail's physical views show power supply status and hardware events per node.
2. For sensor detail (temperatures, fans), use the node's iDRAC.
3. A failed power supply or fan is a hardware replacement: open a Dell service request and use SolVe Online.

## Verify

- All power supplies healthy, no hardware events
