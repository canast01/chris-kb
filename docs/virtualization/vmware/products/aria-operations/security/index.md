---
description: "Aria Operations security overview: authentication sources, access control, certificates, FIPS and hardening, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - security
  - vmware

---
# Aria Operations — Security

<div class="kb-summary">
Security for VMware Aria Operations 8.18: authentication sources for users and groups, roles and scopes for access control, custom certificates and FIPS, and the appliance hardening in Broadcom's guide.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. Broadcom's guide has a full hardening chapter: secure deployment, secure configuration, network security
and communication.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "Users"
n_a: "Authentication\nsource"
n_r: "Roles and scopes"
n_o: "Aria Operations"
n_c: "Certificates, FIPS,\nhardened appliance"
n_u -> n_a
n_a -> n_r
n_r -> n_o
n_o -> n_c
```

## Pages

- [Authentication](authentication.md): local users and authentication sources
- [Access Control](access-control.md): roles, users, groups and scopes
- [Encryption](encryption.md): certificates and FIPS
- [Hardening](hardening.md): passwords, SSH and console
