---
description: "Horizon 8 security overview: authentication, roles, certificates, ciphers, FIPS and backups, from Omnissa's documentation."
tags:
  - horizon
  - security
  - vmware

---
# Horizon — Security

<div class="kb-summary">
Security for Omnissa Horizon 8: Active Directory authentication with optional smart cards, two-factor and True SSO, role-based delegated administration, CA-signed TLS certificates, weak cipher removal, FIPS mode and protecting backups.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "Users"
n_a: "AD, smart card,\n2FA, True SSO"
n_cs: "Connection Server\n(CA-signed cert)"
n_ad: "Administrators"
n_r: "Roles and\naccess groups"
n_u -> n_a
n_a -> n_cs
n_ad -> n_r
n_r -> n_cs
```

## Pages

- [Authentication](authentication.md): Active Directory, smart cards, two-factor and True SSO
- [Access Control](access-control.md): administrator roles and scopes
- [Encryption](encryption.md): TLS certificates and ciphers
- [Hardening](hardening.md): FIPS, firewall, backups and syslog
