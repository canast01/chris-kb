---
description: "Aria Operations for Networks 6.14 security overview: users, roles, certificates and hardening, from Broadcom's documentation."
tags:
  - aria-networks
  - security
  - vmware

---
# Aria Operations for Networks — Security

<div class="kb-summary">
Security for Aria Operations for Networks 6.14: local, LDAP and VMware Identity Manager users with Admin, Member or Auditor roles, account lockout after failed logins, data source certificate validation, custom UI certificates and TLS 1.2/1.3.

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
n_u: "Local, LDAP,\nvIDM users"
n_r: "Admin, Member,\nAuditor"
n_c: "Certificates"
n_v: "Data source validation,\ncustom UI cert"
n_u -> n_r
n_c -> n_v
```

## Pages

- [Authentication](authentication.md): local, LDAP and vIDM sign-in, lockout
- [Access Control](access-control.md): roles
- [Encryption](encryption.md): TLS and certificates
- [Hardening](hardening.md): checklist
