---
description: "Superna Eyeglass hardening: default passwords, AD roles, ports, OS patches and backups, from Superna's 2.15.1 documentation."
tags:
  - dell
  - security

---
# Superna Eyeglass — Hardening

<div class="kb-summary">
Hardening steps for a Superna Eyeglass appliance drawn from Superna's documentation: change default passwords, use AD groups for roles, limit ports, keep the OS patched and keep backups off the appliance.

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
n_a: "Change default\npasswords"
n_b: "AD groups\nfor roles"
n_c: "Limit ports"
n_d: "Patch OS"
n_e: "Backups off\nthe appliance"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Checklist

1. Change the passwords of `admin`, `rwdefend` and `auditor`.
2. Give people access through AD groups mapped to roles, not shared accounts.
3. Allow only the [ports Superna lists](../architecture/ports.md); limit 443, 2011, 2012 and 22 to admin networks.
4. Let the appliance reach the openSUSE mirrors (port 80) for weekly patches, or patch it another way.
5. Give the OneFS `eyeglass` account only the privileges Superna lists.
6. Copy backups off the appliance and protect them.

Never put passwords on command lines.

---

## See also

- [Superna Eyeglass — Authentication](../authentication/)
- [Superna Eyeglass — Access Control](../access-control/)
- [Superna Eyeglass — Encryption](../encryption/)
