---
tags:
  - azure
  - governance
description: "Azure management groups: a simple structure, create and move with commands, protect the root, a place for new subscriptions, and what happens when you move one."
---
# Management Groups

<div class="kb-summary">
Management groups are folders for subscriptions. A role or policy at a folder applies to everything in it, also to what comes later.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: down

root: "Tenant root group"
org: "Company"
plat: "Platform\n(network, logs)"
prod: "Production"
test: "Test"
sb: "Sandbox"

root -> org
org -> plat
org -> prod
org -> test
org -> sb
```

## A structure that works

| Group | Contains | Rules |
|---|---|---|
| Company | Everything | Regions, basic security |
| Platform | Network, sign-in, logs | Only the platform team has rights |
| Production | Production subscriptions | Strict |
| Test | Development and test | Less strict, only cheap sizes |
| Sandbox | Playing around | No connection to the company network, low budget |

- Build it by **rules**, not by departments. Departments change every year.
- Six levels are possible under the root. Two or three are enough.
- Don't assign anything to the **root** itself if you can avoid it. Use your own group directly under it. A mistake at the root hits everything.

## Create

```bash
az account management-group create --name mg-company --display-name "Company"
az account management-group create --name mg-prod --display-name "Production" --parent mg-company
az account management-group subscription add --name mg-prod --subscription <subscription-id>
az account management-group show --name mg-company --expand --recurse
```

The name (ID) can't be changed later, the display name can.

## Rights

A *Global Administrator* doesn't see all management groups automatically. They can give themselves the right for it: **Entra ID** → **Properties** → **Access management for Azure resources**. **Turn it off again afterwards.** Until then this person has User Access Administrator over everything.

## Two settings for the start

Under **Management groups** → **Settings**:

1. **Default management group for new subscriptions**: set it to *Sandbox* or your own group. Otherwise new ones land directly under the root, without your rules.
2. **Require write permissions for creating new management groups**: on. Otherwise every user can create some.

## Moving a subscription

With the move, all inherited roles and policies change **at once**:

- Rights that came from the old group are gone. Who loses access?
- New *Deny* policies apply to everything that's created or changed from now on. Existing resources keep running, but are reported.
- Own role definitions that have the old group in their scope can prevent the move.

First compare what applies on both sides:

```bash
az role assignment list --scope /providers/Microsoft.Management/managementGroups/mg-prod --output table
az policy assignment list --scope /providers/Microsoft.Management/managementGroups/mg-prod --query "[].{name:displayName, mode:enforcementMode}" --output table
```

It can take up to 30 minutes until everything applies.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Group isn't visible | No role at this group | Management Group Reader |
| Subscription can't be moved | Needs rights at the subscription **and** at both groups | Owner of the subscription, Management Group Contributor at both |
| Group can't be deleted | It isn't empty | Move the content first |

## Sources

- [Overview](https://learn.microsoft.com/azure/governance/management-groups/overview)
- [Protect the structure](https://learn.microsoft.com/azure/governance/management-groups/how-to/protect-resource-hierarchy)
- [Example of a structure](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/landing-zone/design-area/resource-org-management-groups)

## See also

- [Subscriptions](../subscriptions/index.md)
- [Policy and Initiative Assignments](../assignments/index.md)
