---
tags:
  - azure
  - governance
description: "Azure tagging standards: which tags you need, set and correct them, enforce them with policy, inherit from the resource group, and find resources without one."
---
# Tagging Standards

<div class="kb-summary">
Tags are small labels on resources: who owns it, what is it for, who pays. A few that are always filled in are better than twenty that nobody maintains.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

rg: "Resource group\nowner, environment"
p: "Policy copies\nthe tags"
r: "Resources"
c: "Bill for\neach team"

rg -> p -> r -> c
```

## Four that are enough

| Tag | Example | For |
|---|---|---|
| `owner` | `team-shop@example.com` | Whom do I call? |
| `environment` | `prod`, `test`, `dev` | May I restart it? |
| `application` | `shop` | What belongs together? |
| `costcenter` | `4711` | Who pays? |

If needed: `criticality` (backup, reaction time) and `end-date` for tests.

**Rules:** fixed values, all in lower case, teams instead of persons. Names of tags don't distinguish upper and lower case, **values do**: `Prod` and `prod` are two lines in the bill.

!!! warning "No secrets in tags"
    Everybody with read access sees them, and they appear in bills and logs. No passwords, no personal data.

## Set

```bash
az tag update --resource-id <resource-id> --operation Merge --tags environment=prod owner=team-shop@example.com
az tag list --resource-id <resource-id> --query properties.tags
```

| `--operation` | Effect |
|---|---|
| `Merge` | Adds and changes, the others stay |
| `Replace` | **Deletes all others** |
| `Delete` | Removes the named ones |

Be careful with `az resource tag --tags` and `az group update --tags`: they replace **all** existing tags.

## Enforce

Tags aren't inherited by themselves. Two ready policies solve that:

1. **Require a tag on resource groups** (*Deny*): one for each tag.
2. **Inherit a tag from the resource group if missing** (*Modify*): copies it to the resources. For old ones, start a remediation task.

So people only have to think about it once, when they create the group. How: [Assignments](../assignments/index.md).

For the bill there's an easier way without touching resources: *tag inheritance* in [Cost Management](../../cost/cost-allocation-tags/index.md).

## Who has none?

```kusto
resourcecontainers
| where type == "microsoft.resources/subscriptions/resourcegroups"
| where isempty(tostring(tags["owner"])) or isempty(tostring(tags["environment"]))
| project name, subscriptionId, owner = tags["owner"], environment = tags["environment"]
```

Which spellings are there?

```kusto
resources
| extend e = tostring(tags["environment"])
| summarize count() by e
| order by count_ desc
```

## Limits

- 50 tags for each resource, name up to 512 characters (storage accounts 128), value up to 256.
- Not every type supports tags, and not every one shows them in the bill.
- The bill shows a tag only **from the day** it was set. It doesn't change the past.

## Names

A tag can be changed, a name usually can't. So put only what never changes into the name: type, application, environment, region, number. For example `vm-shop-prod-weu-01`, `rg-shop-prod-weu`. For storage accounts only lower case letters and digits, 3 to 24 characters, unique worldwide: `stshopprodweu01`.

## Sources

- [Tags](https://learn.microsoft.com/azure/azure-resource-manager/management/tag-resources)
- [Policies for tags](https://learn.microsoft.com/azure/azure-resource-manager/management/tag-policies)
- [What supports tags](https://learn.microsoft.com/azure/azure-resource-manager/management/tag-support)
- [Names](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-best-practices/resource-naming)

## See also

- [Cost Allocation Tags](../../cost/cost-allocation-tags/index.md)
- [Azure Policy](../azure-policy/index.md)
