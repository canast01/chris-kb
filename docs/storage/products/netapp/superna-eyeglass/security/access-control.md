---
description: "Superna Eyeglass access control: built-in users, roles mapped to AD groups and the OneFS service account, from Superna's 2.15.1 documentation."
tags:
  - dell
  - security

---
# Superna Eyeglass — Access Control

<div class="kb-summary">
Access control in Superna Eyeglass: the built-in admin, rwdefend and auditor users, roles mapped to Active Directory groups, and the OneFS eyeglass service account's privileges.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system.

```mermaid
flowchart LR
    G["AD group<br/>DOMAIN\\group"] --> R["Eyeglass role"] --> P["Permissions"]
```

## Users and Roles

- Built-in users: `admin`, `rwdefend` and `auditor`. They ship with default passwords; change them all at deployment.
- Roles are assigned to AD groups, entered as `DOMAIN\groupname`. Prefer groups over individual users.
- On PowerScale, the `eyeglass` service account gets only the privileges Superna's installation guide lists, and its
  sudoers entries are added with `isi_visudo`.

See Superna's [user roles page](https://docs.superna.io/dellcyber/disasterrecovery/configuration/configuration_guide/user_roles/).

---

## See also

- [Superna Eyeglass — Authentication](../authentication/)
- [Superna Eyeglass — Hardening](../hardening/)
- [Superna Eyeglass — Encryption](../encryption/)
