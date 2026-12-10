---
description: "VxRail cluster software stack: package components and versions in 8.0.390, from Dell's release notes."
tags:
  - architecture
  - vxrail
---
# VxRail — Cluster Software Stack

<div class="kb-summary">
The VxRail software stack from Dell's release notes: VxRail Manager and the VxRail System package, ESXi and vSAN, vCenter, and node firmware such as BIOS and iDRAC, all updated together by VxRail LCM; 8.0.390 ships ESXi and vCenter 8.0 Update 3j.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Overview

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page showed vSAN cache drives on every node; vSAN ESA doesn't use cache drives.

```mermaid
flowchart LR
    F["Node firmware:<br/>BIOS, iDRAC"] --> E["ESXi + vSAN"] --> C["vCenter"] --> M["VxRail Manager"]
```

| Layer | 8.0.390 |
|---|---|
| VxRail Manager | 8.0.390 build 29701530 |
| VxRail System | 8.0.390 build 29701531 |
| ESXi and vSAN | 8.0 Update 3j build 25429389 |
| vCenter Server Appliance | 8.0 Update 3j build 25413364 |
| Node firmware | BIOS, iDRAC and others, listed per release |

vSAN can be OSA (cache and capacity drives) or ESA (no cache drive). Dynamic nodes have no local vSAN drives.

---

## See also

- [VxRail — Design Standards](../design-standards/)
- [VxRail — Deploy](../../deploy/)
- [VxRail — Integrations](../integrations/)
