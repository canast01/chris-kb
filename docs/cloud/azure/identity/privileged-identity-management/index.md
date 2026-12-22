---
tags:
  - azure
  - identity
description: "Privileged Identity Management: eligible and active rights, recommended settings, turn on a role step by step, introduce PIM, and common problems."
---
# Azure — Privileged Identity Management (PIM)

<div class="kb-summary">
With PIM, nobody is an administrator all the time. People turn on the right when they need it, for some hours, and with a reason. A stolen account is then much less useful.

*Applies to: Microsoft Entra ID P2 or Entra ID Governance*
</div>

```d2
direction: right

e: "Eligible\n(may turn it on)"
q: "Request: second factor,\nreason, approval"
a: "Active\n(some hours)"
x: "Expires by itself"

e -> q -> a -> x
x -> e
```

## What it covers

| Area | Examples |
|---|---|
| Entra roles | Global Administrator, User Administrator |
| Azure roles | Owner, Contributor on a subscription or resource group |
| Groups | Membership for some hours. This way, one request can turn on several rights |

Every person who can use, approve or review these rights needs an Entra ID P2 or Entra ID Governance license.

## Recommended settings

You set this for each role: PIM → the area → **Settings** → the role.

| Setting | Global Administrator, Owner | Other admin roles |
|---|---|---|
| Active for at most | 1–2 hours | 4–8 hours |
| Second factor | Phishing-resistant, through a Conditional Access authentication context | Yes |
| Reason and ticket | Yes | Reason |
| Approval | Yes, at least two approvers | Usually no |
| Permanently active | Only emergency accounts | No |
| Eligible ends after | 6–12 months | 12 months |
| Email when somebody turns it on | Yes, to the security team | Yes |

"Require multifactor authentication" doesn't ask again if the person already used the second factor in this session. To force a new sign-in every time, use an authentication context, and set the sign-in frequency to **Every time** in its Conditional Access rule.

## Turn on a role

1. Entra admin center → **ID Governance** → **Privileged Identity Management** → **My roles**.
2. Choose **Microsoft Entra roles**, **Groups** or **Azure resources**.
3. **Activate** → as short as you need, with a real reason or ticket number.
4. Wait some minutes. Then load the portal again. For the command line, sign out and in: `az logout`, `az login`.
5. Finished early? **Deactivate**.

## Introduce it

1. Create and test the [emergency accounts](../entra-id/index.md#emergency-accounts).
2. List everybody with permanent rights.
3. Remove rights that nobody needs.
4. Begin with a small group of administrators and one role.
5. Set up approvers in different time zones or on call. Otherwise nobody can work at night.
6. Change permanent to eligible, role by role. **Keep a second session with an active administrator open** while you do it.
7. Create an [access review](https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-create-roles-and-resource-roles-review) every three months.

Applications can't turn on a role by themselves. Give them a small permanent role.

## With PowerShell

```powershell
# What am I eligible for in this subscription?
Get-AzRoleEligibilityScheduleInstance -Scope "/subscriptions/<subscription-id>" -Filter "asTarget()" |
  Select-Object RoleDefinitionDisplayName, ScopeDisplayName, EndDateTime
```

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Role isn't in the list | Not eligible, expired, or wrong area chosen | Check all three areas under **My roles** |
| Active, but no access | Old sign-in | Load again, or sign out and in |
| Request waits | Nobody approves | It expires after 24 hours. Name more approvers |
| "Policy validation failed" | Reason, ticket or second factor missing | Read the settings of the role |
| Long task stops | The time ended | Extend before it ends, or plan more hours |

## Sources

- [What is PIM?](https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-configure)
- [Plan the introduction](https://learn.microsoft.com/entra/id-governance/privileged-identity-management/pim-deployment-plan)
- [Licenses](https://learn.microsoft.com/entra/id-governance/licensing-fundamentals)

## See also

- [RBAC](../rbac/index.md)
- [Entra ID](../entra-id/index.md)
