---
description: "VxRail 8.0.x security overview: accounts, passwords, TLS, FIPS, certificates and STIG hardening, from Dell's documentation."
tags:
  - security
  - vxrail

---
# VxRail — Security

<div class="kb-summary">
Security for VxRail 8.0.x from Dell's Security Configuration Guide: accounts set at first run (iDRAC, vCenter, VxRail Manager root, service and mystic users, node root), password rotation from 8.0.210, TLS 1.2/1.3, optional FIPS mode, certificates, and the VxRail STIG Hardening Package.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system.

```mermaid
flowchart LR
    A["Accounts set<br/>at first run"] --> R["Rotate passwords"]
    C["Certificates"] --> H["STIG package,<br/>FIPS if required"]
```

## Pages

- [Authentication](authentication.md): accounts and sign-in
- [Access Control](access-control.md): roles and password rotation
- [Encryption](encryption.md): TLS, FIPS and certificates
- [Hardening](hardening.md): checklist
