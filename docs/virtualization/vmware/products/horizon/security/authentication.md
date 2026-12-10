---
description: "Horizon 8 authentication: Active Directory, smart cards, two-factor, SAML and True SSO, from Omnissa's documentation."
tags:
  - horizon
  - security
  - vmware

---
# Horizon — Authentication

<div class="kb-summary">
How users sign in to Omnissa Horizon 8: Connection Servers authenticate through Active Directory, optionally with smart cards, two-factor methods such as RADIUS or RSA SecurID, SAML from Omnissa Access, and True SSO through the Enrollment Server.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system.

```mermaid
flowchart LR
    U["User"] --> M{"Method"}
    M -->|"password"| AD["Active Directory"]
    M -->|"smart card"| SC["Certificate"]
    M -->|"2FA"| R["RADIUS or RSA SecurID"]
    M -->|"SAML"| OA["Omnissa Access +<br/>True SSO"]
```

## Methods

| Method | Notes |
|---|---|
| Active Directory | Default; Connection Servers must be in the domain or a trusted domain |
| Smart cards | Certificate-based sign-in; follow Omnissa's smart card setup for your version |
| Two-factor | RADIUS or RSA SecurID; Omnissa's architecture guide lists these as Unified Access Gateway options |
| SAML | Omnissa Access as identity provider; Connection Server as service provider |
| True SSO | Generates short-lived certificates (through the Enrollment Server) so users signed in through Omnissa Access or UAG get Windows sign-in |

Administrators sign in to Horizon Console at `https://<connection-server>/admin` with AD accounts that hold a Horizon
administrator role.

---

## See also

- [Horizon — Access Control](../access-control/)
- [Horizon — Hardening](../hardening/)
