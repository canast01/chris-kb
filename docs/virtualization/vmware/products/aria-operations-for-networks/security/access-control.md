---
description: "Aria Operations for Networks 6.14 access control: Admin, Member and Auditor roles and who can change what, from Broadcom's documentation."
tags:
  - aria-networks
  - security
  - vmware

---
# Aria Operations for Networks — Access Control

<div class="kb-summary">
Roles in Aria Operations for Networks 6.14: Admin has complete access, Member has limited access, and Auditor is read-only; only Admins manage users, LDAP, vIDM, certificate validation and session timeout.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Admin:\ncomplete access"
n_m: "Member:\nlimited"
n_r: "Auditor:\nread-only"
n_a -> n_m
n_m -> n_r
```

## Roles

| Role | Access |
|---|---|
| Admin | Everything, including users, LDAP, vIDM, data source certificate validation and session timeout |
| Member | Limited; no identity, user or system settings |
| Auditor | Read-only; can't create, add, edit or delete |

Assign roles in **User Management** for local, LDAP and vIDM users. Backup and restore are configured only by Admins
(API) or the console user (CLI).

---

## See also

- [Aria Operations for Networks — Authentication](../authentication/)
- [vRNI Security Hardening](../hardening/)
