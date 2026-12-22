---
tags:
  - azure
description: "Azure identity CLI: az ad user/group/sp, az role assignment create, az policy definition create, az keyvault set-policy, and managed identity assignment."
---
# Identity & RBAC

<div class="kb-summary">
Azure identity CLI: `az ad user/group/sp`, `az role assignment create`, `az policy definition create`, `az keyvault set-policy`, and managed identity assignment.

*Applies to: Azure*
</div>

> Part of the Azure CLI Reference.

---

```bash
# Users
az ad user list --output table
az ad user show --id <user_upn>
az ad user create --display-name "Name" --user-principal-name user@domain.com --password <pass>

# Groups
az ad group list --output table
az ad group show --group <group>
az ad group member list --group <group>

# Service principals
az ad sp list --output table
az ad sp show --id <app_id>
az ad sp create-for-rbac --name <name> --role Contributor --scopes /subscriptions/<sub_id>

# App registrations
az ad app list --output table
az ad app show --id <app_id>
```

!!! danger "Commands that changed users, apps or access removed"
    The old block listed access, then gave an account access and **removed** it. If anyone used it, ask the identity, security and app teams to check the affected users, apps, groups, roles and sign-in logs. **Don't delete, recreate or reset anything to undo it.** Use Microsoft's guide, and make one approved change at a time. Find out what uses each account or app first, and make sure another administrator can sign in. This is general safety guidance.

```bash
# List one user's or app's access
az role assignment list --assignee <object-id>

# Show what a role allows
az role definition list --name "<role>"
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```


```d2
direction: down

component_a: "Component A" {shape: rectangle}
component_b: "Component B" {shape: rectangle}
component_c: "Component C" {shape: rectangle}

component_a -> component_b: uses
component_b -> component_c: uses
```

## See also

- [Azure CLI Reference](../index.md)
- [Azure Security](../../security/index.md)
- [Azure Identity](../../identity/index.md)
