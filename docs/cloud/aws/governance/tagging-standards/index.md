---
tags:
  - aws
description: "AWS tagging standards: a short list of required tags, enforce them with tag policies and SCPs, find resources without tags, and correct them."
---
# AWS Tagging Standards

<div class="kb-summary">
Tags answer three questions: who owns it, who pays, and how important is it? Five tags that are always there are better than twenty that are often missing.

*Applies to: AWS Organizations · Resource Groups Tagging API · AWS CLI v2*
</div>

```d2
direction: right

c: "Code\nTerraform, CloudFormation"
s: "SCP\nrefuses without the tag"
t: "Tag policy\nchecks the value"
r: "Resource"
u: "Costs, backup, patches,\nalarms use the tag"

c -> s -> t -> r -> u
```

## A short list

| Tag | Example | Used for |
|---|---|---|
| `owner` | `team-shop` | Questions and findings. A team, not a person |
| `cost-center` | `4711` | Bill |
| `environment` | `prod`, `test`, `dev` | Rights, patches |
| `application` | `shop` | Everything that belongs together |
| `backup` | `daily`, `none` | [Backup plan](../../backup/backup-plans/index.md) |

Upper and lower case matter: `Owner` and `owner` are two different tags. Decide on lower case and fixed values. Never write passwords or personal data into tags, because many people and services can read them.

## Two tools that work together

| | Tag policy | SCP |
|---|---|---|
| Checks the spelling and the value | Yes | Only simply |
| Refuses a resource **without** the tag | **No** | Yes |

This surprises many people: a tag policy with enforcement only stops wrong values. If the tag is missing completely, the resource is still created. With `report_required_tag_for`, a tag policy can report missing tags, and tools such as CloudFormation and Terraform can stop because of it.

**Tag policy**: only these values.

```json
{
  "tags": {
    "environment": {
      "tag_key": { "@@assign": "environment" },
      "tag_value": { "@@assign": ["prod", "test", "dev"] },
      "enforced_for": { "@@assign": ["ec2:instance", "ec2:volume"] }
    }
  }
}
```

**SCP**: no server without an owner.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Deny",
      "Action": "ec2:RunInstances",
      "Resource": "arn:aws:ec2:*:*:instance/*",
      "Condition": { "Null": { "aws:RequestTag/owner": "true" } }
    }
  ]
}
```

Test it first with Auto Scaling, EKS and other services that create servers by themselves. They need the tag in the launch template.

## In Terraform

```hcl
provider "aws" {
  default_tags {
    tags = {
      owner       = "team-shop"
      cost-center = "4711"
      environment = "prod"
    }
  }
}
```

Servers from an Auto Scaling group and their volumes don't get these tags by themselves. Set them in the group and the launch template as well.

## Find what's missing

```bash
# Servers without an owner
aws ec2 describe-instances --query 'Reservations[].Instances[?!not_null(Tags[?Key==`owner`].Value | [0])].[InstanceId,LaunchTime]' --output table

# Everything that breaks the tag policy
aws resourcegroupstaggingapi get-resources --include-compliance-details --exclude-compliant-resources \
  --query 'ResourceTagMappingList[].ResourceARN' --output text
```

Resources that **never had a tag** aren't shown by the second command. To find them, use the AWS Config rule `required-tags` or Resource Explorer with the search `tag:none`.

## Correct them

```bash
aws resourcegroupstaggingapi tag-resources --resource-arn-list <arn-1> <arn-2> --tags owner=team-shop,cost-center=4711
```

Up to 20 resources in one call. If you use Terraform, change the code too, otherwise the next run removes the tags.

For the bill, tags also have to be [turned on as cost allocation tags](../../cost/cost-allocation-tags/index.md). They don't work for the past.

!!! warning "Tags can give rights"
    If a policy checks tags, whoever may change tags can give themselves access. Limit `ec2:CreateTags` and `tag:TagResources` for these tags.

## Sources

- [Tag policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_tag-policies.html)
- [Examples of tag policies](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_example-tag-policies.html)
- [Tagging: whitepaper](https://docs.aws.amazon.com/whitepapers/latest/tagging-best-practices/tagging-best-practices.html)

## See also

- [Cost allocation tags](../../cost/cost-allocation-tags/index.md)
- [AWS Config](../aws-config/index.md)
