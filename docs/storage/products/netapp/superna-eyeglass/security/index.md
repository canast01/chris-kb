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

```mermaid
flowchart LR
    U["Users"] --> A["Authentication<br/>(local or AD)"] --> R["Roles"] --> E["Eyeglass"] -->|"eyeglass account"| P["PowerScale"]
```

## Overview

- [Authentication](authentication.md): local and AD sign-in, 2FA
- [Access Control](access-control.md): built-in users and roles
- [Encryption](encryption.md): TLS to PowerScale and the web interface
- [Hardening](hardening.md): first steps after deployment
