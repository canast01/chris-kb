---
description: "VxRail 8.0.x encryption: TLS, FIPS mode and certificate management, from Dell's documentation."
tags:
  - security
  - vmware
  - vxrail

---
# VxRail — Encryption

<div class="kb-summary">
Encryption in VxRail 8.0.x: TLS 1.2 and 1.3 (TLS 1.3 on VxRail Manager and its APIs since 7.0.320, on vSphere since 8.0.300), optional FIPS mode on the VxRail Manager VM, automated renewal of the VxRail Manager certificate, and importing ESXi and vSphere certificates into VxRail Manager.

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
n_a: "Replace vSphere\ncertificates"
n_b: "Import into\nVxRail Manager"
n_c: "Auto-renew VxRail\nManager certificate"
n_a -> n_b
n_b -> n_c
```

## TLS and FIPS

- VxRail interfaces use TLS 1.2 and 1.3.
- FIPS mode can be turned on in the VxRail Manager VM's operating system. In FIPS mode, TLS 1.2 connections need the EMS
  extension, so older clients can't connect. Dell says to use it only when compliance requires it.

## Certificates

- Configure automated renewal of the VxRail Manager certificate.
- After replacing ESXi host or vSphere SSL certificates, import them into VxRail Manager (the steps differ before and
  after 8.0.300 and 8.0.210).
- Renew the PostgreSQL certificate when needed (Dell's guide has the procedure).

## Data

vSAN data-at-rest and data-in-transit encryption are configured in vSphere; see Broadcom's vSAN documentation.

---

## See also

- [VxRail — Hardening](../hardening/)
- [VxRail — Health Checks](../../operations/health-checks/)
