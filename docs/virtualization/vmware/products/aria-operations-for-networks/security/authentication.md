---
description: "Aria Operations for Networks 6.14 authentication: local, LDAP and vIDM users, API tokens, CLI login and lockout, from Broadcom's documentation."
tags:
  - aria-networks
  - security
  - vmware

---
# Aria Operations for Networks — Authentication

<div class="kb-summary">
Sign-in for Aria Operations for Networks 6.14: local users (admin@local is created at activation), LDAP or LDAPS directories, and VMware Identity Manager; the CLI uses consoleuser; five failed UI logins lock an account for 15 minutes or more.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    U["User"] --> L["Local"]
    U --> D["LDAP / LDAPS"]
    U --> I["VMware Identity<br/>Manager"]
```

## Methods

| Method | Setup |
|---|---|
| Local | `admin@local` is set at activation; add more users in User Management |
| LDAP | **Settings > Identity & Access Management > LDAP**; supports LDAP and LDAPS; then assign roles to LDAP users |
| VMware Identity Manager | Register as an OAuth client in vIDM, configure it under Identity & Access Management, then import users |
| CLI | `consoleuser` over SSH or console |
| API | Token from `POST /api/ni/auth/token`, valid 5 hours |

If you switch from LDAP to vIDM with the same domain, delete the LDAP users and settings first.

## Lockout

Five failed UI logins lock the account for 15 minutes; each later failure adds 15 minutes, up to one day.

---

## See also

- [Aria Operations for Networks — Access Control](../access-control/)
- [vRNI Security Hardening](../hardening/)
