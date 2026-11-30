---
tags:
  - security
  - srm
  - vmware
description: "How SRM signs in to vCenter and the other site, and where it keeps its credentials."
---
# SRM — Authentication

<div class="kb-summary">
How SRM signs in to vCenter and the other site, and where it keeps its credentials.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "User or SRM service account" {shape: rectangle}
s2: "vCenter Single Sign-On" {shape: rectangle}
s3: "Secure TLS connection" {shape: rectangle}
s4: "SRM or vCenter" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
```

## Before you begin

These details come from Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf).

## How SRM Signs In

- **Users** need vCenter administrator credentials the first time they sign in after
  installation. Administrators can then give other users access in the vSphere Client.
- **SRM and vCenter** use vCenter Single Sign-On (SSO), and their connections use TLS.
- **SRM service accounts** get a signed token from vCenter SSO to prove who they are to
  other services.

## Site Pairing

| vCenter setup | Account used by the remote site |
|---|---|
| **Without** Enhanced Linked Mode | Pairing creates an extra service account at each site |
| **With** Enhanced Linked Mode | The remote site uses the same service account |

[Don't change these accounts](access-control.md#service-accounts).

## Stored Credentials

The appliance keeps its database, storage adapter (SRA) and service account credentials in
`/opt/vmware/srm/conf/`.

!!! danger "Treat these files as secrets"
    Don't open, copy, share, move or delete them. Limit who can access the appliance, its
    backups and its VM files.

Before you change an SRA password, find everything that uses the account. Follow the array
vendor's SRA guide, then check the array connection at **both sites**. Don't do this during
a recovery, test, cleanup or reprotect.

---

## See also

- [SRM — Access Control](../access-control/)
- [SRM — Hardening](../hardening/)
