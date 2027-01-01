---
description: "How Horizon 8 works: components, authentication, brokering, display protocols and configuration storage in Horizon LDAP, from Omnissa's documentation."
tags:
  - architecture
  - horizon
  - vmware

---
# Horizon — How It Works

<div class="kb-summary">
How Omnissa Horizon 8 works: the Connection Server authenticates users through Active Directory and sends them to an entitled machine running Horizon Agent; the client then opens a display protocol session (Blast or PCoIP), directly or through a gateway.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Components

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "User signs in"
n_cs: "Connection Server:\nAD auth, entitlements"
n_m: "Pick entitled\nmachine"
n_s: "Blast or PCoIP\nsession to agent"
n_u -> n_cs
n_cs -> n_m
n_m -> n_s
```

| Component | Role |
|---|---|
| Connection Server | Authenticates users through Active Directory and brokers them to entitled desktops and applications |
| Horizon Agent | Installed in desktops, RDS hosts or physical PCs so Connection Servers can manage them and clients can connect |
| Horizon Client | Installed on the user's device; a web browser can be used instead |
| Unified Access Gateway | Appliance for secure external access, usually in the DMZ |
| Enrollment Server | Provides True SSO, so users launched from Omnissa Access or UAG get single sign-on |

## Configuration Storage

Connection Servers keep their configuration in the **Horizon LDAP** repository (the `OmnissaHzeDS` AD LDS instance).
Replicated Connection Servers share it, which is why backing up one instance backs up the pod's configuration.

---

## See also

- [Horizon — Design Standards](../design-standards/)
- [Horizon — Deploy](../../deploy/)
- [VMware Horizon — Integrations](../integrations/)
