---
description: "VxRail 8.0.x access control: vCenter roles, password expiry and password rotation, from Dell's documentation."
tags:
  - security
  - vmware
  - vxrail

---
# VxRail — Access Control

<div class="kb-summary">
Access control for VxRail 8.0.x: vCenter roles control who uses VxRail Manager and the API; most default passwords expire after 90 days; from 8.0.210 VxRail rotates passwords for iDRAC root (iDRAC Configuration) and the VxRail management user (VxRail > Security > Credentials).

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
n_a: "vCenter roles"
n_b: "VxRail Manager,\nAPI"
n_c: "Rotate passwords\n(8.0.210+)"
n_d: "iDRAC, management user"
n_a -> n_b
n_c -> n_d
```

## Roles

Access to VxRail Manager and the VxRail API follows vCenter permissions; give each person or tool only the rights it
needs.

## Passwords

- Most default passwords expire after 90 days; an expired one can't be changed the normal way, so change them early.
- When a management account expires, VxRail Manager mutes health monitoring and shows alerts until it's updated.
- From 8.0.210, rotate:
  - **iDRAC root:** host **Configure > VxRail > iDRAC Configuration > Edit** (Users).
  - **VxRail management user:** cluster **Configure > VxRail > Security > Credentials > Edit**.
  - **vCenter SSO and root:** the vCenter procedures.
- Dell's account and password best practices are in KB 158231.

---

## See also

- [VxRail — Authentication](../authentication/)
- [VxRail — Hardening](../hardening/)
