---
tags:
  - azure
  - governance
description: "Monthly Azure Policy review: queries for all subscriptions, a list for each team, start a new check, repair, and proof for the auditor."
---
# Compliance Review

<div class="kb-summary">
Once a month: which rules are broken, by whom, and is it getting better?

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

s: "1. Numbers"
t: "2. List for\neach team"
f: "3. Repair\nor exempt"
r: "4. Report"

s -> t -> f -> r
r -> s: "next month"
```

## 1. The numbers

In **Resource Graph Explorer**, for all subscriptions:

```kusto
policyresources
| where type == "microsoft.policyinsights/policystates"
| where properties.complianceState == "NonCompliant"
| summarize Resources = dcount(tostring(properties.resourceId)) by Rule = tostring(properties.policyDefinitionName), Effect = tostring(properties.policyDefinitionAction)
| order by Resources desc
```

For ready policies, `Rule` is a long number. Its name: `az policy definition show --name <number> --query displayName`.

Or with a command for one subscription:

```bash
az policy state summarize --query "results.{resources:nonCompliantResources, rules:nonCompliantPolicies}"
```

## 2. A list for each team

```bash
az policy state list --filter "complianceState eq 'NonCompliant'" --top 5000 \
  --query "[].{group:resourceGroup, resource:resourceId, rule:policyDefinitionReferenceId, since:timestamp}" --output tsv > bad.tsv
cut -f1 bad.tsv | sort | uniq -c | sort -rn
```

Find the team through the tag `owner` of the resource group. A list without a name isn't repaired by anybody.

## 3. Repair or exempt

| Case | Way |
|---|---|
| Property is wrong | The team corrects it in its Bicep or Terraform. **Not** only in the portal, otherwise it comes back |
| Something is missing (logs, agent, tag) | [Remediation task](../assignments/index.md#policies-that-repair) |
| Resource isn't needed | Delete it through the team |
| Can't be changed now | [Exemption](../exemptions/index.md) with an end date |
| Rule makes no sense | Change the rule |

Afterwards start a new check. Without it, the result can be a day old:

```bash
az policy state trigger-scan --resource-group <rg>
```

The command waits until it's finished. For a whole subscription, add `--no-wait`.

## 4. The report

Four numbers are enough: percent compliant, new cases, solved cases, open exemptions. Compare them with last month.

**For the auditor:** Azure keeps only the newest state, and changes for a short time. If you have to prove how it was in March, export it every month, or send the data to a workspace. Standards such as ISO or PCI: **Defender for Cloud** → **Regulatory compliance** → **Download report**.

## What the states mean

| State | Means |
|---|---|
| Compliant | Fits |
| Non-compliant | Doesn't fit |
| Exempt | Exemption |
| Conflicting | Two policies contradict each other |
| Not started | Not checked yet |
| Unknown | Somebody must judge it by hand |

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| 100 %, but you don't believe it | The policy applies to no resource at all | Look at the number of checked resources |
| Percentage jumps | Many new resources, or a new rule | Look at numbers, not percent |
| Resource is already deleted | Old state | New check |

## Sources

- [Get results](https://learn.microsoft.com/azure/governance/policy/how-to/get-compliance-data)
- [What the states mean](https://learn.microsoft.com/azure/governance/policy/concepts/compliance-states)
- [Queries](https://learn.microsoft.com/azure/governance/policy/samples/resource-graph-samples)

## See also

- [Azure Policy](../azure-policy/index.md)
- [Secure Score](../../security/secure-score/index.md)
