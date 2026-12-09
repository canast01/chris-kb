---
description: "Aria Operations for Logs authentication: local passwords, Active Directory, Workspace ONE Access and VMware SSO, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - security
  - vmware

---
# Aria Operations for Logs — Authentication

<div class="kb-summary">
How users sign in to VMware Aria Operations for Logs 8.18: local accounts with strong passwords, Active Directory (one default domain, no child domains), VMware Workspace ONE Access, or VMware Single Sign-On.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. Configure sign-in in **Configuration > Authentication** as a Super Admin user.

```mermaid
flowchart LR
    U["User"] --> L["Local account"]
    U --> AD["Active Directory<br/>(one default domain)"]
    U --> W["Workspace ONE Access<br/>(child domains too)"]
    U --> S["VMware SSO"]
```

## Options

- **Local accounts**: passwords need at least 8 characters, with upper case, lower case, a number and a special
  character.
- **Active Directory**: set one default domain. Child domains aren't supported this way; use Workspace ONE Access for
  them. Switching to a different domain breaks sign-in for existing AD users and loses their saved data.
- **Workspace ONE Access** and **VMware Single Sign-On** are also supported.

## If AD Sign-in Fails

Check the password hasn't expired and the account isn't locked, the domain, connectivity, and that the appliance and
domain controller clocks agree.

---

## See also

- [Aria Ops for Logs — Access Control](../access-control/)
- [Aria Ops for Logs — Hardening](../hardening/)
