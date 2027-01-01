---
description: "VxRail 8.0.x hardening checklist: network isolation, iDRAC, passwords, STIG package, Secure Boot and connectivity, from Dell's documentation."
tags:
  - security
  - vmware
  - vxrail

---
# VxRail — Hardening

<div class="kb-summary">
Hardening VxRail 8.0.x based on Dell's Security Configuration Guide: keep the cluster on a restricted management network, isolate iDRAC, change and rotate default passwords, apply the VxRail STIG Hardening Package, use UEFI and ESXi Secure Boot, and keep secure connectivity to Dell.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page had iDRAC settings we couldn't check against Dell's guide; they've been removed.
VxRail Manager itself has no extra security settings beyond those Dell documents.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Restricted\nmanagement network"
n_b: "Isolate iDRAC"
n_c: "Rotate passwords"
n_d: "STIG package"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Checklist

1. Keep management interfaces behind firewalls on restricted networks; use L3 firewalls or NSX for workload traffic.
2. Isolate iDRAC interfaces and use strong passwords.
3. Change every default password after deployment and rotate them (8.0.210 and later).
4. Apply the **VxRail STIG Hardening Package** if your version is supported.
5. Turn on UEFI Secure Boot and ESXi Secure Boot (appendices in Dell's guide).
6. Turn on FIPS mode only if compliance requires it.
7. Keep secure connectivity to Dell for alerts and updates, and monitor and audit access.

---

## See also

- [VxRail — Access Control](../access-control/)
- [VxRail — Authentication](../authentication/)
- [VxRail — Health Checks](../../operations/health-checks/)
