---
tags:
  - azure
  - cost
description: "Split Azure costs with tags: inherit tags in the bill, find costs without a tag, divide shared services, and start with showing before charging."
---
# Cost Allocation Tags

<div class="kb-summary">
With tags you can say which team or application causes which costs. That works only if nearly everything has one.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

t: "Tag at the\nresource group"
i: "Inheritance in\nCost Management"
u: "Each line of\nthe bill"
r: "Report for\neach team"

t -> i -> u -> r
```

## 1. Which tag?

One is enough: `costcenter`. Which others there are and how to enforce them: [Tagging Standards](../../governance/tagging-standards/index.md).

## 2. Turn on inheritance

Some resources can't have tags or don't pass them to the bill. *Tag inheritance* solves that: tags of the subscription and the resource group are written to each line of the bill. The resources themselves don't change.

1. **Cost Management** → scope: billing account (EA), billing profile (MCA) or subscription.
2. **Settings** → **Configuration** (with MCA: **Manage billing profile**) → **Tag inheritance** → **Edit** → **Automatically apply subscription and resource group tags to new data**.
3. Decide what wins if the resource has the same tag with another value.

It takes up to 24 hours and applies to the **current month**, not to the past.

## 3. What has no tag?

**Cost analysis** → **Group by** → **Tag** → `costcenter`. The bar **Untagged** should be under 5 %. Otherwise nobody believes the report.

If there's more: reservations, support and Marketplace often have no tag. Put them in an extra line "shared", don't hide them.

## 4. Shared services

Firewall, hub and logs belong to everybody. Three ways:

| Way | Good for |
|---|---|
| One line "platform", nobody pays | Start |
| Fixed percentage for each team | Simple and predictable |
| By share of the other costs or by traffic | Fair, but more work |

With EA and MCA there are *cost allocation rules*: **Cost Management** → **Settings** → **Cost allocation**. They move costs in the views, **not on the invoice**.

## 5. First show, then charge

1. **Show** (*showback*): every team gets its costs each month. That alone often changes something, because nobody knew the numbers before.
2. Correct mistakes for three months.
3. **Charge** (*chargeback*): only when nobody argues about the numbers any more.

A mail each month by itself: save the view in cost analysis with a filter on the tag → **Subscribe**.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Tag is there, but not in the report | Set only today; the past doesn't change | Wait until next month |
| `Shop` and `shop` are separate | Values distinguish upper and lower case | Policy with fixed values |
| VMs of Kubernetes have no team | They belong to the cluster | *Kubernetes cost views*, by namespace |
| Tag not in the list | Service doesn't send it | Turn on inheritance |

## Sources

- [Tag inheritance](https://learn.microsoft.com/azure/cost-management-billing/costs/enable-tag-inheritance)
- [Allocation rules](https://learn.microsoft.com/azure/cost-management-billing/costs/allocate-costs)
- [Tags in the bill](https://learn.microsoft.com/azure/cost-management-billing/costs/understand-cost-mgt-data)

## See also

- [Tagging Standards](../../governance/tagging-standards/index.md)
- [Azure Cost Management](../cost-management/index.md)
