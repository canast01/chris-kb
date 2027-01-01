---
description: "Superna Eyeglass security overview: users and roles, AD sign-in, the eyeglass service account, 2FA and network access, from Superna's 2.15.1 documentation."
tags:
  - dell
  - security

---
# Superna Eyeglass — Security

<div class="kb-summary">
Security for Superna Eyeglass Disaster Recovery Edition: the built-in users and roles, Active Directory sign-in through PowerScale, the OneFS service account, two-factor sign-in, and limiting network access.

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
n_u: "Users"
n_a: "Authentication\n(local or AD)"
n_r: "Roles"
n_e: "Eyeglass"
n_p: "PowerScale"
n_u -> n_a
n_a -> n_r
n_r -> n_e
n_e -> n_p: "eyeglass account"
```

## Overview

- [Authentication](authentication.md): local and AD sign-in, 2FA
- [Access Control](access-control.md): built-in users and roles
- [Encryption](encryption.md): TLS to PowerScale and the web interface
- [Hardening](hardening.md): first steps after deployment
