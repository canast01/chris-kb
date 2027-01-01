---
description: "Aria Automation authentication: Workspace ONE Access, directory users and groups, and Identity & Access Management, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - security
  - vmware

---
# Aria Automation — Authentication

<div class="kb-summary">
How users sign in to VMware Aria Automation 8.18: through Workspace ONE Access (VMware Identity Manager), which imports users and groups from your directory. Role assignments are managed in Identity & Access Management.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_d: "Directory (AD, LDAP)"
n_i: "Workspace ONE\nAccess"
n_a: "Aria Automation:\nIdentity & Access\nManagement"
n_d -> n_i
n_i -> n_a
```

## How It Works

- Aria Automation uses **Workspace ONE Access** to import and manage users and groups. You import an existing instance
  or deploy a new one when installing.
- If Lifecycle deployed Workspace ONE Access, users and groups are managed through Lifecycle and Workspace ONE Access.
- Role assignments for single-tenant deployments are made on the **Identity & Access Management** page.
- Avoid `vracli reset vidm`: it resets Workspace ONE Access settings and breaks the link between users and their
  resources.

---

## See also

- [Aria Automation — Access Control](../access-control/)
- [Aria Automation — Hardening](../hardening/)
