---
tags:
  - azure
  - governance
description: "Azure Policy: what each effect does, find a ready policy, assign it safely, write your own rule, repair old resources, and find out why something was forbidden."
---
# Azure Policy

<div class="kb-summary">
A policy checks each resource against a rule. It can report, forbid, or repair by itself.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

u: "Somebody creates\na resource"
p: "Policy checks"
d: "Forbidden"
ok: "Created"
r: "Reported"
f: "Repaired"

u -> p
p -> d: "Deny"
p -> ok: "fits"
p -> r: "Audit"
p -> f: "Modify,\nDeployIfNotExists"
```

## The words

| Word | Means |
|---|---|
| Definition | The rule: "storage only with HTTPS" |
| [Initiative](../initiatives/index.md) | Several rules together |
| [Assignment](../assignments/index.md) | The rule applies **here** |
| [Exemption](../exemptions/index.md) | But not for this one |

## What a policy can do

| Effect | What happens | Old resources |
|---|---|---|
| `Audit` | Only reports | Are reported |
| `Deny` | Creating or changing is refused | Keep running, are reported |
| `Modify` | Sets a tag or property | Only with a remediation task |
| `DeployIfNotExists` | Creates what's missing, for example a diagnostic setting | Only with a remediation task |
| `AuditIfNotExists` | Reports what's missing | Are reported |
| `DenyAction` | Refuses deleting | Protected at once |
| `Disabled` | Nothing | |

**A policy never switches off anything that's running.**

## Find a ready one

There are over a thousand. Search before you write:

```bash
az policy definition list --query "[?policyType=='BuiltIn' && contains(displayName, 'public IP')].{name:displayName, id:name}" --output table
```

## Introduce a policy

1. Assign it with **Audit**, or a *Deny* policy with `--enforcement-mode DoNotEnforce`.
2. Wait one day and look who's affected: [Compliance Review](../compliance-review/index.md).
3. Talk to the teams. Repair or exempt.
4. Turn on *Deny* for the test group. Wait two weeks.
5. Then for production.

If you skip steps 1 to 3, the pipelines of other teams stop on a Friday afternoon.

## Write your own

Example: resource groups must have a tag, and its name can be chosen.

```json
{
  "mode": "All",
  "parameters": {
    "tagName": { "type": "String" }
  },
  "policyRule": {
    "if": {
      "allOf": [
        { "field": "type", "equals": "Microsoft.Resources/subscriptions/resourceGroups" },
        { "field": "[concat('tags[', parameters('tagName'), ']')]", "exists": "false" }
      ]
    },
    "then": { "effect": "deny" }
  }
}
```

```bash
jq .policyRule policy.json > rule.json
jq .parameters policy.json > params.json
az policy definition create --name rg-needs-tag --display-name "Resource groups need a tag" --mode All \
  --rules rule.json --params params.json --management-group mg-company
```

- Create it at the **management group**. Otherwise you can use it only in one subscription.
- `"mode": "All"` is needed for resource groups. `Indexed` checks only resources with tags and a location.
- The names of fields: `az provider show --namespace Microsoft.Storage --expand "resourceTypes/aliases" --query "resourceTypes[?resourceType=='storageAccounts'].aliases[].name" --output tsv`

Keep policies in Git, like programs.

## Why was it forbidden?

The error `RequestDisallowedByPolicy` names the policy and the assignment. In the activity log you find who was affected:

```bash
az monitor activity-log list --offset 1d --query "[?operationName.value=='Microsoft.Authorization/policies/deny/action'].{time:eventTimestamp, who:caller, on:resourceId}" --output table
```

Write a **message** in the assignment that says what's allowed and whom to ask. It saves many calls.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| No effect right after the assignment | Takes 5 to 15 minutes | Wait, sign in again |
| No compliance result | The first check takes about 30 minutes, then once a day | `az policy state trigger-scan` |
| Remediation fails | Identity of the assignment has no rights | Give it the role that the policy names |
| Deny although it's correct | Second policy | Read all names in the error text |

## Sources

- [Overview](https://learn.microsoft.com/azure/governance/policy/overview)
- [Effects](https://learn.microsoft.com/azure/governance/policy/concepts/effect-basics)
- [Ready policies](https://learn.microsoft.com/azure/governance/policy/samples/built-in-policies)
- [Find problems](https://learn.microsoft.com/azure/governance/policy/troubleshoot/general)

## See also

- [Policy and Initiative Assignments](../assignments/index.md)
- [Hardening](../../security/hardening/index.md)
