---
description: "Aria Operations for Logs security overview: roles and data sets, sign-in options, certificates, FIPS and hardening, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - security
  - vmware

---
# Aria Operations for Logs — Security

<div class="kb-summary">
Security for VMware Aria Operations for Logs 8.18: user accounts and role-based access, Active Directory and Workspace ONE sign-in, certificates and FIPS, and hardening the appliance.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. The root account can reach every security setting on the appliance; protecting it matters most.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "Users"
n_a: "Authentication\n(local, AD, WS1, SSO)"
n_r: "Roles and\ndata sets"
n_l: "Logs and settings"
n_u -> n_a
n_a -> n_r
n_r -> n_l
```

## Pages

- [Authentication](authentication.md): local accounts, Active Directory, Workspace ONE Access and SSO
- [Access Control](access-control.md): roles, permissions and data sets
- [Encryption](encryption.md): certificates, TLS ingestion and FIPS
- [Hardening](hardening.md): root account, network placement, patches and sessions
