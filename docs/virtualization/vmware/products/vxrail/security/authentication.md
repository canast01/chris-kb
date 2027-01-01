---
description: "VxRail 8.0.x authentication: vCenter SSO, VxRail Manager and node accounts, and iDRAC, from Dell's documentation."
tags:
  - security
  - vmware
  - vxrail

---
# VxRail — Authentication

<div class="kb-summary">
Sign-in for VxRail 8.0.x: administrators use vCenter SSO (which can integrate with AD or an identity provider) for the vSphere Client and the VxRail API; VxRail Manager has root, service and mystic accounts, nodes have root, and iDRAC has root, all set at first run.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "Admin"
n_s: "vCenter SSO\n(AD or IdP)"
n_v: "vSphere Client,\nVxRail API"
n_m: "VxRail Manager:\nmystic, root"
n_u -> n_s
n_s -> n_v
n_u -> n_m
```

## Accounts

| Component | Account | Purpose |
|---|---|---|
| vCenter | administrator@vsphere.local, root | SSO and appliance administration |
| VxRail Manager | root, service user, mystic | OS administration, service, basic diagnostics |
| VxRail node | root, customer-defined management user | ESXi administration, VxRail management (stored in the VxRail lockbox) |
| iDRAC | root | Server management |

All are set by the customer at first run. Integrate AD or an identity provider with vCenter SSO for central password
and account policies.

---

## See also

- [VxRail — Access Control](../access-control/)
- [VxRail — Hardening](../hardening/)
