---
description: "VxRail iDRAC: configuration through VxRail Manager, users, password rotation, isolation and iDRAC log bundles, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — iDRAC

<div class="kb-summary">
Managing iDRAC on VxRail nodes from VxRail Manager: set IPv4/IPv6 and VLAN settings and add iDRAC users under Configure > VxRail > iDRAC Configuration, rotate the iDRAC root password from 8.0.210, and keep iDRAC on an isolated network.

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
n_a: "Host > Configure"
n_b: "VxRail > iDRAC\nConfiguration"
n_c: "IP, VLAN,\nusers"
n_a -> n_b
n_b -> n_c
```

- Dell's security guide recommends isolating iDRAC interfaces and using strong passwords.

## Configure iDRAC

1. In the vSphere Client, select the host, **Configure > VxRail > iDRAC Configuration**.
2. **Edit** IPv4 or IPv6 settings, and VLAN settings, then **Apply**.
3. **Add** iDRAC users here. Don't create iDRAC user names with spaces: Dell's release notes record an upgrade failure
   caused by one (VXP-88950, fixed in 8.0.330).
4. From 8.0.210, rotate the iDRAC root password with **Edit** in the Users window.

## Logs

VxRail Manager can collect an iDRAC log bundle ([Support Bundles](../vxrail-manager/support-bundles.md)).

## Verify

- iDRAC Configuration shows the expected IP, VLAN and users
