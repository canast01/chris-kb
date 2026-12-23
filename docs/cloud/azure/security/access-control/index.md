---
tags:
  - azure
  - security
description: "Azure access control in practice: which role for which team, admin rights for a limited time, programs without passwords, own roles, and a check every three months."
---
# Azure — Access Control

<div class="kb-summary">
Everybody gets only the rights they need, only where they need them, and strong rights only for some hours.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

p: "Person"
g: "Group"
r: "Role,\nfor example Contributor"
s: "Resource group"
pim: "PIM: owner rights\nfor some hours"

p -> g -> r -> s
p -> pim -> s
```

## Before you begin

- You need **User Access Administrator**, **Role Based Access Control Administrator** or **Owner** where you want to give rights.
- How roles and places work together is on [Azure RBAC](../../identity/rbac/index.md).
- Taking rights away can stop programs. Look first at what the account does: [Activity Log](../../monitoring/activity-log/index.md).

## Who gets what?

| Team | Role | Where |
|---|---|---|
| Everybody in IT | Reader | Subscription |
| Application team | Contributor | Its own resource group |
| Network team | Network Contributor | Resource group of the network |
| Backup team | Backup Operator | Resource group of the vault |
| Service desk | Virtual Machine Contributor, or an own role "restart only" | Resource groups with VMs |
| Security team | Security Reader | Management group |
| Pipeline | Contributor | Only the resource group it changes |
| Platform team | Owner, **only through PIM** | Management group |

**Rules that prevent most problems:**

- Rights go to **groups**, not to persons.
- At most three permanent owners for each subscription.
- **Contributor** can read keys of storage accounts, and so all data in them. It isn't a harmless role.
- To log on to a VM, a right in Azure isn't enough: **Virtual Machine User Login** or **Administrator Login**.

## Strong rights only for a time

With **Privileged Identity Management** (PIM), a person *may* become owner. For that they enter a reason, use the second factor, and the right ends after some hours. It needs Entra ID P2. How to set it up: [PIM](../../identity/privileged-identity-management/index.md).

## Programs

| Runs | Use |
|---|---|
| In Azure | [Managed identity](../../identity/managed-identities/index.md) |
| GitHub, GitLab, other clouds | Federation (OIDC), without a password |
| Somewhere else | App with a **certificate**, only if nothing else works |

Which apps still have passwords, and until when?

```bash
az ad app list --all --query "[?passwordCredentials[0]].{app:displayName, until:passwordCredentials[0].endDateTime}" --output table
```

## Your own role

Only if no built-in role fits. Example: start and restart VMs, nothing else.

```json
{
  "Name": "VM Restart Operator",
  "Description": "Can see, start and restart VMs",
  "Actions": [
    "Microsoft.Compute/virtualMachines/read",
    "Microsoft.Compute/virtualMachines/instanceView/read",
    "Microsoft.Compute/virtualMachines/start/action",
    "Microsoft.Compute/virtualMachines/restart/action",
    "Microsoft.Resources/subscriptions/resourceGroups/read"
  ],
  "AssignableScopes": ["/subscriptions/<subscription-id>"]
}
```

```bash
az role definition create --role-definition @vm-restart.json
```

`NotActions` doesn't forbid anything. It only leaves something out of this role. If another role allows it, it's allowed.

## Every three months

```bash
az role assignment list --all --query "[?roleDefinitionName=='Owner' || roleDefinitionName=='User Access Administrator'].{who:principalName, kind:principalType, role:roleDefinitionName, where:scope}" --output table
az role assignment list --all --query "[?principalName==''].{id:principalId, role:roleDefinitionName, where:scope}" --output table
```

The first list shows strong rights. The second shows entries whose account may no longer exist; check that before you remove them.

Then ask for each person: do they still work here, and still in this team? Entra ID can ask the team leaders by itself (*access reviews*, P2 for simple ones, more in Entra ID Governance).

## Sources

- [Good practice for roles](https://learn.microsoft.com/azure/role-based-access-control/best-practices)
- [All built-in roles](https://learn.microsoft.com/azure/role-based-access-control/built-in-roles)
- [Own roles](https://learn.microsoft.com/azure/role-based-access-control/custom-roles)

## See also

- [Azure RBAC](../../identity/rbac/index.md)
- [Authentication](../authentication/index.md)
