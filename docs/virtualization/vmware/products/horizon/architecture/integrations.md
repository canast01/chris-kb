---
description: "Horizon 8 integrations: vCenter, Active Directory, Omnissa Access, True SSO, event database, syslog and load balancers, from Omnissa's documentation."
tags:
  - architecture
  - horizon
  - vmware
---
# Horizon — Integrations

<div class="kb-summary">
What Omnissa Horizon 8 integrates with: vCenter for desktop capacity, Active Directory for users and machine accounts, Omnissa Access and True SSO, event databases and syslog, load balancers and Unified Access Gateway.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Integrations

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system.

```mermaid
flowchart LR
    H["Horizon pod"] --> V["vCenter"]
    H --> AD["Active Directory"]
    H --> OA["Omnissa Access,<br/>True SSO"]
    H --> E["Event database,<br/>syslog"]
    LB["Load balancer, UAG"] --> H
```

| Integration | Use |
|---|---|
| vCenter | Capacity for pools; added in Horizon Console with a dedicated vCenter user |
| Active Directory | User authentication, groups and OUs for remote desktops; instant-clone domain administrator |
| Omnissa Access and Enrollment Server | Single sign-on with True SSO |
| Event database (SQL Server or PostgreSQL) and syslog | Event reporting and retention |
| Load balancers | Spread clients across Connection Servers or UAGs; health check on `/favicon.ico` |

---

## See also

- [Horizon — How It Works](../how-it-works/)
- [Horizon — Deploy](../../deploy/)
