---
description: "Aria Operations for Logs access control: users, roles, permissions, data sets and AD groups, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - security
  - vmware

---
# Aria Operations for Logs — Access Control

<div class="kb-summary">
Role-based access control in VMware Aria Operations for Logs 8.18: users, predefined and custom roles, permissions with access levels, and data sets that limit which logs a role can see.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. Manage access in **Management > Access Control** as a Super Admin user, or a role with the Access control
permission at Edit level.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_u: "User or\nAD group"
n_r: "Role"
n_p: "Permissions"
n_d: "Data sets\n(filters)"
n_u -> n_r
n_r -> n_p
n_r -> n_d
```

## How It Works

- **Roles** collect permissions and data sets, and are given to users or AD groups.
- **Permissions** have access levels and control what users can do. Predefined roles can be changed, except Super Admin.
- **Data sets** are filters that limit which events a role can see, in Explore Logs and dashboards. They can be added to
  any role except Super Admin.

## Good Practice

- Give access through AD groups rather than one user at a time.
- Keep Super Admin to a few named people; use custom roles for everything else.
- Use data sets for logs that contain sensitive information.

---

## See also

- [Aria Ops for Logs — Authentication](../authentication/)
- [Aria Ops for Logs — Hardening](../hardening/)
