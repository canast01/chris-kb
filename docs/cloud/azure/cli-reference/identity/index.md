---
tags:
  - azure
  - cli
  - identity
description: "Azure CLI commands for identity: check who has access, assign roles to groups, managed identities, app registrations, and secrets that expire soon."
---
# Identity & RBAC

<div class="kb-summary">
See who has access to what, and give rights to groups instead of single people. Roles in Azure and roles in Entra ID are two different things.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

p: "Person"
g: "Group"
r: "Role\n(what)"
s: "Scope\n(where)"
a: "Role assignment"

p -> g -> a
r -> a
s -> a
```

| | Azure roles | Entra ID roles |
|---|---|---|
| For | VMs, networks, storage | Users, groups, apps |
| Example | Owner, Contributor, Reader | User Administrator |
| Command | `az role assignment` | Entra admin center, or `az rest` with Microsoft Graph |

## Who has access?

```bash
# Everybody with rights on a resource group, also inherited ones
az role assignment list --resource-group <rg> --include-inherited \
  --query "[].{who:principalName, type:principalType, role:roleDefinitionName, where:scope}" --output table

# Everything that one person has, also through groups
az role assignment list --all --assignee <user@example.com> --include-groups \
  --query "[].{role:roleDefinitionName, where:scope}" --output table

# Who are the owners of the subscription?
az role assignment list --role Owner --scope /subscriptions/<subscription-id> \
  --query "[].{who:principalName, type:principalType}" --output table
```

`--all` means the current subscription, not all of them. Rights that a person can turn on for some hours with Privileged Identity Management aren't in these lists.

## What does a role allow?

```bash
az role definition list --name "Virtual Machine Contributor" \
  --query "[].permissions[0].{actions:actions, notActions:notActions, dataActions:dataActions}"
```

Rights for **data** are under `dataActions`. "Owner" has none. That's why an owner can't read blobs without another role.

## Give access

```bash
GROUP_ID=$(az ad group show --group "team-shop" --query id --output tsv)

az role assignment create --assignee-object-id "$GROUP_ID" --assignee-principal-type Group \
  --role "Virtual Machine Contributor" \
  --scope /subscriptions/<subscription-id>/resourceGroups/rg-shop-prod
```

- Take the smallest role and the smallest scope.
- Avoid Owner and "User Access Administrator". They can give themselves everything.
- It can take up to 10 minutes until it works. People may have to sign in again.

To remove access, look up the exact assignment first. Check what uses it, and that a second administrator can still sign in. Then remove that **one** assignment by its ID, not by a filter.

## Users and groups

```bash
az ad signed-in-user show --query "{name:displayName, id:id}"
az ad user show --id <user@example.com> --query "{name:displayName, id:id}"
az ad group member list --group "team-shop" --query "[].displayName" --output tsv
az ad group member check --group "team-shop" --member-id <object-id>
```

Create users in the directory they come from, not here. `az ad user create` needs a password in the command, and that's visible in the history.

## Managed identity

The best way for an application in Azure. There's no password that can leak or expire.

```bash
az vm identity assign --resource-group <rg> --name <vm>
az vm identity show --resource-group <rg> --name <vm> --query principalId --output tsv
```

Then give this ID a role, as above, with `--assignee-principal-type ServicePrincipal`.

## Apps with secrets

Which secrets expire soon?

```bash
az ad app list --all --query "[?passwordCredentials].{name:displayName, appId:appId, ends:passwordCredentials[].endDateTime | join(', ', @)}" --output table
```

`az ad sp create-for-rbac` shows a password on the screen, and some examples on the web give it the role Contributor for the whole subscription. Use federated credentials instead: `az ad app federated-credential --help`.

## Sources

- [List role assignments](https://learn.microsoft.com/azure/role-based-access-control/role-assignments-list-cli)
- [Assign roles](https://learn.microsoft.com/azure/role-based-access-control/role-assignments-cli)
- [Azure roles and Entra roles](https://learn.microsoft.com/azure/role-based-access-control/rbac-and-directory-admin-roles)

## See also

- [Azure Identity](../../identity/index.md)
- [RBAC](../../identity/rbac/index.md)
