---
tags:
  - azure
  - governance
description: "Azure Policy initiatives: ready packages for standards, build your own, one place for the values, turn off a single rule, and versions."
---
# Initiatives (Policy Sets)

<div class="kb-summary">
An initiative puts many policies in one package. You assign it once and get one result.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

p1: "Policy: regions"
p2: "Policy: HTTPS"
p3: "Policy: tags"
i: "Initiative\n'Company basics'"
a: "One assignment"

p1 -> i
p2 -> i
p3 -> i
i -> a
```

## Why a package?

- One assignment instead of thirty. There can be only 200 for each place.
- One percentage in the report.
- A new rule comes into the package, and applies everywhere at once. That's an advantage and a danger.

Even for a single policy, a package is a good idea if you expect more.

## Ready packages

| Package | For |
|---|---|
| Microsoft cloud security benchmark | Basis; Defender for Cloud assigns it by itself |
| ISO 27001, PCI DSS, NIST SP 800-53, CIS | Showing the auditor |
| Enable Azure Monitor for VMs with AMA | Agent on all servers |
| Enable audit category group resource logging | Logs of all services |

```bash
az policy set-definition list --query "[?policyType=='BuiltIn' && contains(displayName, 'ISO')].{name:displayName, id:name}" --output table
```

!!! note "Green doesn't mean certified"
    The packages check only what can be measured in Azure. A standard also demands processes, training and contracts.

## Build your own

`basics.json`:

```json
[
  {
    "policyDefinitionReferenceId": "regions",
    "policyDefinitionId": "/providers/Microsoft.Authorization/policyDefinitions/e56962a6-4747-49cd-b67b-bf8b01975c4c",
    "parameters": { "listOfAllowedLocations": { "value": "[parameters('regions')]" } }
  },
  {
    "policyDefinitionReferenceId": "storage-https",
    "policyDefinitionId": "/providers/Microsoft.Authorization/policyDefinitions/404c3081-a854-4457-ae30-26a93ef643f9",
    "parameters": { "effect": { "value": "[parameters('storageEffect')]" } }
  }
]
```

`params.json`:

```json
{
  "regions": { "type": "Array", "metadata": { "displayName": "Allowed regions" } },
  "storageEffect": { "type": "String", "allowedValues": ["Audit", "Deny", "Disabled"], "defaultValue": "Audit" }
}
```

```bash
az policy set-definition create --name company-basics --display-name "Company basics" \
  --definitions basics.json --params params.json --management-group mg-company
```

**Give each effect its own parameter.** Then you can turn a single rule from *Audit* to *Deny* without changing the package. The `policyDefinitionReferenceId` is needed for exemptions, so choose readable names.

## Change without surprises

1. Change it in Git, with a second person.
2. New rules always start with `Audit`.
3. First the test group, then production.
4. Mark the change in the metadata: `"version": "1.2.0"`.

If an old package has parameters without a standard value and you add a new one, existing assignments break. So always give a `defaultValue`.

## How is each rule doing?

```bash
az policy state summarize --policy-set-definition company-basics --management-group mg-company \
  --query "policyAssignments[].policyDefinitions[].{rule:policyDefinitionReferenceId, bad:results.nonCompliantResources}" --output table
```

## Sources

- [Structure](https://learn.microsoft.com/azure/governance/policy/concepts/initiative-definition-structure)
- [Ready packages](https://learn.microsoft.com/azure/governance/policy/samples/built-in-initiatives)

## See also

- [Azure Policy](../azure-policy/index.md)
- [Compliance Review](../compliance-review/index.md)
