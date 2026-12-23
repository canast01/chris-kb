---
tags:
  - azure
  - governance
description: "Azure Policy exemptions: when they're right, create one with an end date, only for one rule of a package, who may do it, and find old ones."
---
# Policy Exemptions

<div class="kb-summary">
An exemption says: this rule doesn't apply to this resource, for this reason, until this day.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

r: "Request:\nreason, end date"
c: "Security team\ndecides"
e: "Exemption"
x: "End date:\nrule applies again"

r -> c -> e -> x
```

## Which category?

| Category | Means | Example |
|---|---|---|
| `Mitigated` | The goal is reached in another way | Virus protection from another company |
| `Waiver` | We accept the risk for some time | Old application, will be switched off in June |

If many ask for the same exemption, the **rule** is wrong. Then change the rule.

## Create

```bash
az policy exemption create --name legacy-shop-tls --display-name "Shop needs TLS 1.0 until June, ticket CHG0012345" \
  --policy-assignment <assignment-id> --exemption-category Waiver \
  --expires-on 2027-06-30T22:00:00Z \
  --scope <resource-id> --policy-definition-reference-ids storage-https
```

- As **small** as possible: one resource rather than the resource group.
- `--policy-definition-reference-ids`: only this rule of the package. Without it, **all** rules of the package are off for this resource.
- Always with a ticket number and an end date.

## After the end date

The rule applies again by itself. The exemption stays in the list as expired; nobody deletes it for you. The resource keeps running, but with a *Deny* rule **you can't change it any more** until it fits. So speak to the team four weeks before.

## Who may do that?

It needs `Microsoft.Authorization/policyExemptions/write`, and also `policyAssignments/exempt/action` at the assignment. The roles **Resource Policy Contributor** and **Security Admin** have them. Application teams should request exemptions, not create them themselves.

## Find old ones

```kusto
policyresources
| where type == "microsoft.authorization/policyexemptions"
| extend until = todatetime(properties.expiresOn), kind = tostring(properties.exemptionCategory), name2 = tostring(properties.displayName)
| extend state = case(isnull(until), "no end date", until < now(), "expired", until < now() + 30d, "ends soon", "ok")
| where state != "ok"
| project state, name2, kind, until, id
| order by state asc
```

Run it in **Resource Graph Explorer** once a month. Everything with "no end date" gets one.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Still forbidden | Exemption is for another assignment | Compare the assignment ID with the error text |
| Still shown as a problem | Next check hasn't run | `az policy state trigger-scan --resource-group <rg>` |
| Exemption is gone | It was at a resource that was deleted and created again | Create it again, or at the resource group |

## Sources

- [Exemption](https://learn.microsoft.com/azure/governance/policy/concepts/exemption-structure)
- [Exclude or exempt?](https://learn.microsoft.com/azure/governance/policy/concepts/scope)

## See also

- [Policy and Initiative Assignments](../assignments/index.md)
- [Secure Score](../../security/secure-score/index.md)
