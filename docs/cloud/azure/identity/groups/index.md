---
tags:
  - azure
  - identity
description: "Entra ID groups for Azure access: naming, assigned and dynamic membership, nested groups, groups for admin roles, and removing a group safely."
---
# Azure — Groups

<div class="kb-summary">
Give access to groups, never to single people. Then you see at once who has access, and somebody who changes teams loses the old rights.

*Applies to: Microsoft Entra ID*
</div>

```d2
direction: right

p: "People"
g1: "Group: shop team"
g2: "Group: shop-prod-reader"
r: "Role Reader on\nrg-shop-prod"

p -> g1 -> g2 -> r
```

## Which kind of group?

| Kind | For |
|---|---|
| Security group | Access to Azure. Use this one |
| Microsoft 365 group | A team with mailbox and files. The members often add people themselves, so be careful with rights |
| Assigned members | Somebody adds each person |
| Dynamic members | A rule adds them, for example by department. Needs P1 |

Put the purpose into the name: `az-shop-prod-reader` tells you subscription, environment and role. Give each group **two owners**.

## Commands

```bash
az ad group create --display-name az-shop-prod-reader --mail-nickname az-shop-prod-reader \
  --description "Reader on rg-shop-prod. Owner: shop team"
az ad group owner add --group az-shop-prod-reader --owner-object-id <object-id>
az ad group member add --group az-shop-prod-reader --member-id <object-id>
az ad group member list --group az-shop-prod-reader --query "[].{name:displayName, mail:mail}" --output table
```

`member list` shows only direct members. To see the people in nested groups too:

```bash
az rest --method GET --url "https://graph.microsoft.com/v1.0/groups/<group-id>/transitiveMembers/microsoft.graph.user" \
  --query "value[].displayName" --output tsv
```

Long lists come in pages of 100. The answer then has an `@odata.nextLink`.

## Dynamic groups

Examples of rules:

```text
(user.department -eq "Finance") and (user.accountEnabled -eq true)
(user.userType -eq "Guest")
(user.jobTitle -startsWith "Engineer")
```

- Use **Validate rules** in the portal with some people before you save.
- You can't add or remove anybody by hand.
- It's usually updated within some hours. In large directories or with many changes, it can take more than 24 hours. So don't use it to take away rights urgently.
- **Who may change the attribute decides who gets in.** If people can edit their own department in Active Directory, they can give themselves access.
- Complicated rules with `-contains` or `-match` slow down all groups. Use `-eq` or `-startsWith`.
- The old preview of `memberOf` ended on November 3, 2026. The new version needs an Entra ID Governance license.

## Nested groups

| Works with nested groups | Doesn't |
|---|---|
| Azure roles | Entra roles: a group for these can't contain groups |
| Conditional Access | Assigning people to enterprise applications |
| | Licenses for groups |

One level is enough. With more, nobody can say who has access.

## Groups for Entra roles

A group can get a role such as "User Administrator" only if you chose this **when you created it** (`isAssignableToRole`). You can't change it later. Only Privileged Role Administrators and the owners of the group can change its members. Dynamic members aren't possible.

## Delete a group

1. Check where it's used: roles in **all** subscriptions, Conditional Access, applications, licenses, Teams.
2. Pay special attention to Conditional Access. If the group is **excluded** from a rule or is the only one **in** it, deleting it changes who's protected.
3. Write down the members and the ID.
4. Remove the rights first and wait a week. Nobody complains? Then delete it.

Security groups and Microsoft 365 groups in the cloud can be restored **for 30 days**. A new group with the same name has a new ID and gets none of the old rights.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| New member still has no access | Old sign-in | Sign out and in again. Azure needs some minutes |
| Removed member still has access | The token is still valid, usually up to about an hour, sometimes longer | If it's urgent, revoke the sessions |
| Dynamic group stays empty | Rule or attribute is wrong | **Validate rules**, and check the attribute of the user |
| Members can't be changed | The group comes from Active Directory | Change it there |

## Sources

- [Rules for dynamic groups](https://learn.microsoft.com/entra/identity/users/groups-dynamic-membership)
- [Groups for Entra roles](https://learn.microsoft.com/entra/identity/role-based-access-control/groups-concept)
- [Restore a deleted group](https://learn.microsoft.com/entra/identity/users/groups-restore-deleted)

## See also

- [RBAC](../rbac/index.md)
- [Conditional Access](../conditional-access/index.md)
