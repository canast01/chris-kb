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

```mermaid
flowchart LR
    U["Users"] --> A["AD, smart card,<br/>2FA, True SSO"] --> CS["Connection Server<br/>(CA-signed cert)"]
    AD["Administrators"] --> R["Roles and<br/>access groups"] --> CS
```

## Pages

- [Authentication](authentication.md): Active Directory, smart cards, two-factor and True SSO
- [Access Control](access-control.md): administrator roles and scopes
- [Encryption](encryption.md): TLS certificates and ciphers
- [Hardening](hardening.md): FIPS, firewall, backups and syslog
