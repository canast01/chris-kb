---
tags:
  - aws
  - architecture
description: "A set of design standards for AWS that you can adapt: accounts, names, tags, networks, access, security and storage, and how each one is enforced."
---
# AWS: Design Standards

<div class="kb-summary">
A standard only helps if something checks it. This page is an example that you can adapt. For each rule, it shows how to enforce it.

*Applies to: AWS*
</div>

```d2
direction: right

s: "Standard\nwritten down"
t: "Terraform module\nright from the start"
p: "Policy (SCP)\nforbids the worst"
c: "AWS Config\nfinds the rest"
f: "Ticket to the owner"

s -> t
s -> p
s -> c -> f
f -> t: "improve the module"
```

## Accounts and Regions

| Rule | Enforced by |
|---|---|
| Production and tests are in separate accounts | [Account structure](../../governance/account-structure/index.md) |
| No systems in the management account | Review |
| Only approved Regions | [SCP](../../governance/service-control-policies/index.md#example-protect-the-log-and-stay-in-the-region) |
| Nobody can turn off CloudTrail | SCP |

## Names

A good name shows environment, Region, kind and purpose: `prod-euw1-sg-shop-web`.

- Lowercase letters, numbers and hyphens. That works in every service.
- S3 bucket names are unique worldwide, and everybody can test whether one exists. Don't put secret project names or account numbers in it.
- Names that are part of a certificate are public too.
- Put things that can change, such as the owner, into [tags](../../governance/tagging-standards/index.md) and not into the name.

## Networks

| Rule | Reason |
|---|---|
| Address ranges come from a central list, or from IPAM | Ranges that overlap can't be connected later |
| At least two zones, better three | Failure of a zone |
| Private subnets are larger than public ones | EKS and Lambda need many addresses |
| A [regional NAT gateway](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateways-regional.html), or one for each zone, in production | No dependency on one zone |
| Endpoints for S3 and DynamoDB in every VPC | Free, and saves NAT costs |
| Flow logs in every VPC | Needed for troubleshooting and after an attack |

See [Plan addresses](../../networking/vpc/index.md#plan-addresses).

## Access

| Rule | Enforced by |
|---|---|
| People sign in with Identity Center and MFA | SCP that forbids creating IAM users |
| Programs use [roles](../../identity/iam-roles/index.md), not keys | Config rule for old access keys |
| Roles made by automation have a permissions boundary | Condition in the policy of the automation |
| Rights are reviewed twice a year | [Permission review](../../identity/permission-review/index.md) |

## Security

| Rule | Enforced by |
|---|---|
| Everything is encrypted | Default settings for EBS and S3, Config rules |
| No public buckets | Block Public Access for the whole organization |
| No ports for administration open to the internet | Security Hub control `EC2.19` |
| GuardDuty and Security Hub in all accounts | Delegated administrator with *auto-enable* |
| Servers use only IMDSv2 | Default setting of the account |

## Storage and backup

| Rule | Enforced by |
|---|---|
| Each bucket has a [lifecycle rule](../../storage/s3-lifecycle/index.md) that at least removes incomplete uploads | Terraform module |
| Each production system has a tag that selects a [backup plan](../../backup/backup-plans/index.md) | Backup Audit Manager |
| A copy of the backups is in another account | [Vault](../../backup/backup-vaults/index.md) with a lock |

## Exceptions

Write down who approved it, why, and until when. An exception without an end date becomes the new standard.

## Sources

- [Well-Architected Framework](https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html)
- [Security reference architecture](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-reference-architecture/welcome.html)
- [Tagging](https://docs.aws.amazon.com/whitepapers/latest/tagging-best-practices/tagging-best-practices.html)

## See also

- [How it works](../how-it-works/index.md)
- [Compliance review](../../governance/compliance-review/index.md)
