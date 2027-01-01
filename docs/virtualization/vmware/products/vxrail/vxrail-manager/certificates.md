---
description: "VxRail Manager certificates: automatic renewal, importing ESXi and vSphere certificates, PostgreSQL certificate, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — VxRail Manager Certificates

<div class="kb-summary">
Certificates for VxRail Manager: it enrolls and renews its own certificate automatically (you can edit the renewal), and after replacing ESXi or vSphere certificates you import them into VxRail Manager; the PostgreSQL certificate has its own renewal procedure.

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
n_a: "Auto-renewal"
n_v: "VxRail Manager"
n_b: "New ESXi/vSphere\ncertificates"
n_a -> n_v
n_b -> n_v: "import"
```

- Plan certificate changes in a maintenance window.

## Tasks

| Task | Note |
|---|---|
| VxRail Manager certificate | Enrolled and renewed automatically; edit the renewal settings if needed |
| ESXi host certificates | Import into VxRail Manager (procedures differ for 8.0.240 and earlier, and 8.0.300 and later) |
| vSphere SSL certificates | Import into VxRail Manager (8.0.201 and earlier, or 8.0.210 and later) |
| PostgreSQL certificate | Renew with Dell's procedure |

See also [Encryption](../security/encryption.md).

## Verify

- VxRail Manager connects to vCenter and hosts without certificate errors
