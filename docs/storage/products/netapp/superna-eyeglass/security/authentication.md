---
description: "Superna Eyeglass authentication: local accounts, AD sign-in proxied through PowerScale over SMB 445, and 2FA, from Superna's 2.15.1 documentation."
tags:
  - dell
  - security

---
# Superna Eyeglass — Authentication

<div class="kb-summary">
How users sign in to Superna Eyeglass: local appliance accounts, or Active Directory accounts checked through a PowerScale cluster over SMB, plus two-factor status with igls.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "user@domain"
n_e: "Eyeglass"
n_p: "PowerScale\nSystem zone"
n_a: "Active Directory"
n_u -> n_e
n_e -> n_p: "SMB 2, port 445"
n_p -> n_a
```

## Sign-in Types

- **Local** accounts on the appliance.
- **Active Directory** through PowerScale: the cluster's System zone needs an AD provider, and SMB 2 on port 445 must be
  open. Users sign in as `<sam account name>@<DNS domain name>`.

`igls admin auth` lists the AD domains set up for sign-in. `igls auth 2fa --command status` shows two-factor status.

Earlier versions of this page described LDAP and Kerberos connections from the appliance that Superna's docs don't
mention.

---

## See also

- [Superna Eyeglass — Access Control](../access-control/)
- [Superna Eyeglass — Hardening](../hardening/)
- [Superna Eyeglass — Encryption](../encryption/)
