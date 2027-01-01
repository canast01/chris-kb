---
description: "Horizon 8 access control: predefined roles, custom roles, access groups, privilege scopes and super users, from Omnissa's documentation."
tags:
  - horizon
  - security
  - vmware

---
# Horizon — Access Control

<div class="kb-summary">
Access control in Omnissa Horizon 8: role-based delegated administration with predefined and custom roles, applied to the root access group or narrower access groups, and federation access groups in Cloud Pod Architecture.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_g: "AD user or group"
n_r: "Role"
n_ag: "Access group\n(root or narrower)"
n_g -> n_r
n_r -> n_ag
```

## Predefined Roles

Predefined roles can't be changed. They include **Administrators**, **Administrators (Read only)**, **Local
Administrators**, **Inventory Administrators**, **Global Configuration and Policy Administrators**, **Help Desk
Administrators** (and read-only versions), **Agent Registration Administrators** and **Forensic Administrator**.

- Administrators on the root access group are super users with full access; keep this role to very few people.
- `vdmadmin`, `vdmimport` and `lmvutil` need Administrators on the root access group. Administrators (Read only) can
  run `vdmexport` but not those.
- Custom roles can be built from individual privileges (**Settings > Administrators > Role Privileges**).

## Scopes

Privileges are scoped as global, access group, federation group (Cloud Pod Architecture) or combinations. Combining
roles can grant more than either role alone, so review assignments.

---

## See also

- [Horizon — Authentication](../authentication/)
- [Horizon — Hardening](../hardening/)
