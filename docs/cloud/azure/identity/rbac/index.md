---
tags:
  - azure
  - identity
description: "Azure role-based access control: scopes, the most useful roles, management and data rights, custom roles, conditions, and a review of who is Owner."
---
# Azure — RBAC

<div class="kb-summary">
A role assignment says: this group may do this, here. Rights add up and are inherited downwards. You can't take away on a resource group what was given on the subscription.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: down

m: "Management group"
s: "Subscription"
g: "Resource group"
r: "Resource"

m -> s: "inherits"
s -> g: "inherits"
g -> r: "inherits"
```

## The important roles

| Role | May | Attention |
|---|---|---|
| Reader | See everything | Doesn't see secrets or data in blobs |
| Contributor | Change and delete everything | Can fetch storage keys, and run commands as administrator in VMs |
| Owner | Everything, also give rights | At most three for each subscription |
| User Access Administrator | Only give rights | As strong as Owner: they can make themselves Owner |
| Role Based Access Control Administrator | Give rights, can be limited with conditions | Better than User Access Administrator |

Small roles are nearly always better: "Virtual Machine Contributor", "Network Contributor", "Backup Operator", "Monitoring Reader".

## Management and data

Many services have two kinds of rights:

| | Example | Role |
|---|---|---|
| Manage | Create a storage account | Storage Account Contributor |
| Use the data | Read a blob | Storage Blob Data Reader |
| Manage | Create a key vault | Key Vault Contributor |
| Use the data | Read a secret | Key Vault Secrets User |

An Owner who gets `403` when reading a blob needs a data role.

## Give access

Always to a group, with the smallest role, on the smallest scope. The commands are in [Identity & RBAC](../../cli-reference/identity/index.md#give-access).

For administrators, use [Privileged Identity Management](../privileged-identity-management/index.md), so that the right is active only for some hours.

## Let others give access, but only a little

With a **condition**, a team can give rights, but only certain roles to certain people. In the portal: **Access control (IAM)** → **Add role assignment** → **Role Based Access Control Administrator** → **Conditions** → "Allow user to only assign selected roles to selected principals". Leave out Owner and the two administrator roles.

## Custom roles

Use one only if no built-in role fits. You have to maintain it yourself.

```json
{
  "Name": "VM Operator",
  "IsCustom": true,
  "Description": "See, start, restart and deallocate VMs",
  "Actions": [
    "Microsoft.Compute/virtualMachines/read",
    "Microsoft.Compute/virtualMachines/instanceView/read",
    "Microsoft.Compute/virtualMachines/start/action",
    "Microsoft.Compute/virtualMachines/restart/action",
    "Microsoft.Compute/virtualMachines/deallocate/action",
    "Microsoft.Resources/subscriptions/resourceGroups/read"
  ],
  "NotActions": [],
  "AssignableScopes": ["/subscriptions/<subscription-id>"]
}
```

```bash
az role definition create --role-definition @vm-operator.json
az role definition list --custom-role-only true --output table
```

- `NotActions` **doesn't forbid anything**. It only leaves something out of this role. Another role can still allow it.
- Avoid `*`. New functions of Azure would be included automatically.
- Before you change a role, look in **every** scope for who uses it.

## Quarterly review

1. Who is Owner or User Access Administrator? Fewer than four people for each subscription?
2. Which rights belong to single people instead of groups?
3. Which entries say "Identity not found"? The account was deleted.
4. Which guests have access?
5. Which applications are Contributor on a whole subscription?

```bash
# Rights that were given to single people
az role assignment list --all --query "[?principalType=='User'].{who:principalName, role:roleDefinitionName, where:scope}" --output table
```

Before you remove anything, ask the owner and find out what uses it. Remove one entry at a time, and keep a second administrator who can sign in.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| `AuthorizationFailed` right after giving access | It takes up to 10 minutes | Wait, then sign in again |
| Role is there, still no access | A **deny assignment**, for example from a deployment stack or a managed application | **Access control (IAM)** → **Deny assignments** |
| Portal shows it, blob gives `403` | Data role missing, or the firewall of the account | See above |
| Application has no access | Wrong ID used | Take the object ID of the **service principal**: `az ad sp show --id <app-id> --query id` |
| `RoleAssignmentExists` | It's already there | Nothing to do |
| `RoleAssignmentLimitExceeded` | At most 4,000 in a subscription | Use groups, and give rights higher up |

## Sources

- [What is Azure RBAC?](https://learn.microsoft.com/azure/role-based-access-control/overview)
- [Best practices](https://learn.microsoft.com/azure/role-based-access-control/best-practices)
- [Delegate with conditions](https://learn.microsoft.com/azure/role-based-access-control/delegate-role-assignments-overview)
- [Troubleshoot Azure RBAC](https://learn.microsoft.com/azure/role-based-access-control/troubleshooting)

## See also

- [Groups](../groups/index.md)
- [Access control](../../security/access-control/index.md)
