---
description: "VxRail field reference: UI locations, API calls, VxRail Manager tools and Dell resources, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — Field Reference

<div class="kb-summary">
A one-page VxRail field reference: where to look in the vSphere Client, the VxRail API calls Dell documents, the /mystic tools on VxRail Manager, and where Dell publishes procedures.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Overview

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page were an unfinished template with empty tables; it's been rewritten.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "vSphere Client\nVxRail views"
n_a: "VxRail API"
n_t: "/mystic tools"
n_d: "SolVe, Dell Support"
n_u -> n_a
n_a -> n_t
n_t -> n_d
```

| Need | Where |
|---|---|
| Health, drives, nodes, power, NICs | vSphere Client, VxRail views |
| Connectivity heartbeat, support account | VxRail > Support |
| iDRAC settings and users | Host > Configure > VxRail > iDRAC Configuration |
| Management user passwords | Cluster > Configure > VxRail > Security > Credentials |
| Status by API | `GET /rest/vxm/v1/system`, `/hosts`, `/cluster` |
| Log bundle | `/mystic/generateLogBundle` as root, or `POST /rest/vxm/v1/support/logs` |
| VxRail Manager backup | `/mystic/vxm_backup_restore/` |
| Procedures | SolVe Online for VxRail |
