---
tags:
  - aws
description: "AWS cost allocation tags: turn tags on for the bill, waiting times, costs without a tag, shared costs, and cost categories."
---
# AWS Cost Allocation Tags

<div class="kb-summary">
A tag on a resource isn't on the bill yet. You have to turn it on in the management account first. So do this at the beginning, before anyone asks for the costs per team.

*Applies to: AWS Billing and Cost Management · AWS CLI v2*
</div>

```d2
direction: right

r: "1. Resource gets\nthe tag cost-center"
w: "2. Wait up to\n24 hours"
a: "3. Turn it on\nin the management account"
x: "4. Wait up to\n24 hours"
c: "5. Costs per tag in\nCost Explorer"

r -> w -> a -> x -> c
```

## Turn on a tag

```bash
aws ce list-cost-allocation-tags --status Inactive --type UserDefined --query 'CostAllocationTags[].TagKey'
aws ce update-cost-allocation-tags-status --cost-allocation-tags-status TagKey=cost-center,Status=Active TagKey=application,Status=Active
```

This only works in the management account. Also turn on `aws:createdBy`, which AWS sets itself. It shows who created a resource.

## For the past

Normally, costs are only assigned from the day the tag was turned on. You can ask for up to 12 months back:

```bash
aws ce start-cost-allocation-tag-backfill --backfill-from 2026-01-01T00:00:00Z
```

This only helps if the resource already **had** the tag at that time. A tag that's added today doesn't change yesterday.

## Costs without a tag

In Cost Explorer, group by the tag. The row **No tag key** shows the rest. Filter it, and group by service.

| Reason | Solution |
|---|---|
| The tag was forgotten | [Find and correct](../../governance/tagging-standards/index.md#find-whats-missing) |
| Different spelling, such as `Cost-Center` | Correct it. Each spelling is its own tag |
| Volumes and snapshots of a server | Tags aren't copied by themselves. Set them in the launch template and backup plan |
| Things that can't have a tag, such as some data transfer, support or taxes | Share them by a rule, see below |

It will never be 100 %. If 90 % or more has a tag, the numbers are good enough for decisions.

## Without tags: accounts

If every team has its own accounts, most of the question is already answered. Accounts always work, and nobody can forget them. See [Account structure](../../governance/account-structure/index.md).

## Cost categories

With **cost categories**, you put accounts, tags and services together into groups, for example "Shop" = two accounts + the tag `application=shop`. You can also share common costs, such as the network account, evenly or by usage. They work without changing any resource.

## Sources

- [Turn on tags](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/activating-tags.html)
- [Backfill](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/cost-allocation-backfill.html)
- [Cost categories](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/manage-cost-categories.html)

## See also

- [Tagging standards](../../governance/tagging-standards/index.md)
- [Cost Explorer](../cost-explorer/index.md)
