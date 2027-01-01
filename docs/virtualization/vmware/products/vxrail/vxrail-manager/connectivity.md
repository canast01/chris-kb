---
description: "VxRail Manager connectivity: Dell service connectivity, heartbeat, support account and API connection flags, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — VxRail Manager Connectivity

<div class="kb-summary">
VxRail Manager connectivity: service connectivity to Dell (direct or through secure connect gateway) with a heartbeat shown under VxRail > Support, a linked Dell Support account, and the vCenter and network connection flags in the /system API.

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
n_v: "VxRail Manager"
n_d: "Dell backend"
n_c: "vCenter"
n_v -> n_d: "direct or\nsecure connect gateway"
n_v -> n_c
```

- Connected clusters get upgrade bundle information and prechecks automatically; disconnected ones need manual uploads.

## Check

1. **VxRail > Support**: the connectivity heartbeat is recent, and the Dell Support account is linked.
2. `GET /rest/vxm/v1/system`: `vc_connected` and `network_connected` are true.
3. You can review the configuration data sent through service connectivity.

## Verify

- Recent heartbeat and both connection flags true
