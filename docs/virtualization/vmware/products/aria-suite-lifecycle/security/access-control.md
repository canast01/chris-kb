---
description: "Aria Suite Lifecycle access control: admin@local, LCM Cloud Admin and role assignment to VMware Identity Manager users, from Broadcom's 8.18 documentation."
tags:
  - aria-lcm
  - security
  - vmware

---
# Aria Suite Lifecycle — Access Control

<div class="kb-summary">
Access control in VMware Aria Suite Lifecycle 8.18: admin@local, the LCM Cloud Admin role, other roles given to VMware Identity Manager users, and limiting who can change products.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "vIDM user\nor group"
n_r: "Lifecycle role"
n_s: "Services they\ncan use"
n_u -> n_r
n_r -> n_s
```

## Roles

- **admin@local** has all rights.
- **LCM Cloud Admin** also has access to all settings in Identity and Tenant Management.
- Other roles can be given to VMware Identity Manager users in **User Management**; the guide's role list describes
  what each allows.

## Good Practice

- Keep admin@local for break-glass use and store its password in a vault.
- Give named administrators roles through VMware Identity Manager groups.
- Review role assignments when people change jobs.

---

## See also

- [Aria Suite Lifecycle — Authentication](../authentication/)
- [Aria Suite Lifecycle — Hardening](../hardening/)
