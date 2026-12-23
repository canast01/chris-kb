---
tags:
  - azure
  - governance
description: "Assign Azure policies and initiatives: the right level, only watch at first, values, exclusions, rights for automatic repair, and changing an assignment without a gap."
---
# Policy and Initiative Assignments

<div class="kb-summary">
A policy does nothing until you assign it. The assignment says where it applies, with which values, and whether it only watches.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

d: "Definition or\ninitiative"
a: "Assignment:\nplace, values, mode"
s: "Management group,\nsubscription or\nresource group"
i: "Identity for\nrepairs"

d -> a -> s
a -> i
```

## Where?

As high as the rule applies **without** many exceptions:

| Level | Example |
|---|---|
| Management group "Company" | Allowed regions |
| Management group "Production" | Backup is required |
| Subscription | Special rules for one application |
| Resource group | Only for tests |

It's inherited downwards. Several assignments add up; the strictest wins.

## Assign, only watching

```bash
az policy assignment create --name allowed-regions --display-name "Only European regions" \
  --policy e56962a6-4747-49cd-b67b-bf8b01975c4c \
  --scope /providers/Microsoft.Management/managementGroups/mg-company \
  --params '{"listOfAllowedLocations":{"value":["westeurope","northeurope","global"]}}' \
  --enforcement-mode DoNotEnforce
```

- `e56962a6-…` is the ready policy *Allowed locations*.
- `DoNotEnforce`: results are shown, but nothing is refused.
- For an initiative, use `--policy-set-definition` instead of `--policy`.
- The name can have up to 24 characters at a management group.

Later turn it on:

```bash
az policy assignment update --name allowed-regions --scope /providers/Microsoft.Management/managementGroups/mg-company --enforcement-mode Default
```

## A message that helps

```bash
az policy assignment non-compliance-message create --name allowed-regions \
  --scope /providers/Microsoft.Management/managementGroups/mg-company \
  --message "Only West Europe and North Europe are allowed. Questions: cloud-team@example.com"
```

## Policies that repair

`Modify` and `DeployIfNotExists` need an identity with rights:

```bash
az policy assignment create --name logs-to-ws --scope <scope> --policy <policy-id> --params @params.json \
  --mi-system-assigned --location <region> --role Contributor --identity-scope <scope>
```

Give only the role that the definition names under `roleDefinitionIds`, not always Contributor. New resources are repaired by themselves. For the **old** ones:

```bash
az policy remediation create --name logs-old --policy-assignment <assignment-id> --resource-group <rg>
az policy remediation show --name logs-old --resource-group <rg> --query "{state:provisioningState, done:deploymentStatus}"
```

Start with one resource group. As standard, one task repairs 500 resources.

## Exclusion or exemption?

| | Exclusion (`--not-scopes`) | [Exemption](../exemptions/index.md) |
|---|---|---|
| Visible in the report | No | Yes |
| End date | No | Yes |
| Reason | No | Yes |
| For | Whole areas such as Sandbox | Single cases |

## What applies here?

```bash
az policy assignment list --resource-group <rg> --disable-scope-strict-match --query "[].{name:displayName, mode:enforcementMode, from:scope}" --output table
```

`--disable-scope-strict-match` also shows the inherited ones.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| New resource is allowed although it's forbidden | Mode `DoNotEnforce`, or less than 15 minutes old | Check the mode |
| Repair does nothing | Identity without a role; the portal gives it by itself, commands don't always | Give the role at the right place |
| Values can't be changed | Definition doesn't allow it | Update the assignment with `--params`, or a new version of the definition |

## Sources

- [Assignment](https://learn.microsoft.com/azure/governance/policy/concepts/assignment-structure)
- [Repair](https://learn.microsoft.com/azure/governance/policy/how-to/remediate-resources)

## See also

- [Azure Policy](../azure-policy/index.md)
- [Initiatives](../initiatives/index.md)
