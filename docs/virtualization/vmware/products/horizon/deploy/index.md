---
description: "Deploying Horizon 8: prerequisites, standard and replica Connection Server installs, data recovery password, firewall rules and adding vCenter, from Omnissa's documentation."
tags:
  - deployment
  - horizon
  - vmware
search:
  boost: 1.5

---
# Horizon — Deploy

<div class="kb-summary">
Deploying Omnissa Horizon 8 following Omnissa's installation guide: prepare Active Directory, a vCenter user and certificates, install a standard Connection Server with a data recovery password, add replicas, then add vCenter in Horizon Console.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system.

- A dedicated Windows Server machine per Connection Server, with a static IP address
  ([Design Standards](../architecture/design-standards.md)). It can't share a machine with other Horizon components.
- Active Directory accounts and groups, and a vCenter user with the Administrator role or Omnissa's minimum privileges.
- A CA-signed TLS certificate for production, and a **data recovery password** stored safely: you need it to restore
  encrypted backups.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Prepare AD, vCenter\nuser, certificates"
n_b: "Install standard\nConnection Server"
n_c: "Install replicas"
n_d: "Horizon Console:\nlicence, add vCenter"
n_e: "Pools and\nentitlements"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Steps

1. Run the Connection Server installer and choose **Horizon Standard Server**. Choose IPv4 or IPv6, FIPS mode if
   required, and (2503 and later) the directory partition naming for single pod or Cloud Pod Architecture.
2. Enter the data recovery password, choose whether to install the PCoIP Secure Gateway, and let the installer configure
   Windows Firewall (or open the [ports](../architecture/ports.md) yourself).
3. Name the AD group allowed full administration.
4. Install replicas with **Horizon Replica Server**, pointing to an existing Connection Server.
5. Sign in to Horizon Console (`https://<connection-server>/admin`), add the licence, then **Settings > Servers** to add
   vCenter with its user.

## Verify

- Horizon Console shows every Connection Server and vCenter as healthy under Monitor > Infrastructure (2503 and later)

---

## See also

- [Horizon — How It Works](../architecture/how-it-works/)
- [VMware Horizon — Health Checks](../operations/health-checks/)
- [VMware Horizon — Common Issues](../troubleshooting/common-issues/)
