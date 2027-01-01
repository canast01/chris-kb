---
description: "Aria Operations access control: roles, scopes, users and groups, and predefined roles, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - security
  - vmware

---
# Aria Operations — Access Control

<div class="kb-summary">
Access control in VMware Aria Operations 8.18: roles define permissions, and users or groups get a role on a scope of objects. Predefined roles include Administrator, PowerUser, ReadOnly and ContentAdmin.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_g: "User or group"
n_r: "Role\n(permissions)"
n_s: "Scope\n(objects)"
n_g -> n_r
n_r -> n_s
```

## Model

- **Administration > Control Panel > Access Control** holds users, user groups, roles and scopes.
- A **role** is a set of permissions, such as menu access, actions and API access.
- A **scope** limits which objects a user or group sees.
- Predefined roles include **Administrator**, **PowerUser**, **PowerUserMinusRemediation**, **ContentAdmin** and
  **ReadOnly**.

## Good Practice

- Give roles to directory groups rather than individuals.
- Use ReadOnly for viewers, and restrict roles that can run actions on vCenter.
- Review role assignments regularly.

---

## See also

- [Aria Operations — Authentication](../authentication/)
- [Aria Operations Security Hardening](../hardening/)
