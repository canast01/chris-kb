---
tags:
  - aws
  - certifications
description: "AWS weak areas: IAM policy evaluation, VPC connections, S3 classes, RDS copies, and security groups against network ACLs."
---
# AWS Weak Areas

<div class="kb-summary">
Five AWS topics that are easy to mix up, each with one table.

*Applies to: AWS certifications, checked on 2026-12-31*
</div>

## Is the request allowed?

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
d: "Explicit Deny anywhere?"
r: "Limits of the organization\nallow it? (RCP, SCP)"
p: "Policy on the user, role\nor resource allows it?"
b: "Permissions boundary\nand session allow it?"
y: "Allowed"
n: "Denied"
d -> n: "yes"
d -> r: "no"
r -> p: "yes"
p -> b: "yes"
b -> y: "yes"
```

- **Every step must say yes.** Any "no" means denied.
- SCPs, RCPs and boundaries **never give** rights. They only limit them.
- SCPs don't affect the management account.
- **Same account:** a policy on the user *or* on the resource is enough. A resource policy that names a user or a role session directly can even pass the boundary.
- **Other account:** you need **both**, the policy on the user *and* on the resource.

## Connect VPCs

| | Peering | Transit Gateway | PrivateLink |
|---|---|---|---|
| Connects | Two VPCs | Many VPCs and data centres | One service |
| Goes through to a third VPC | No | Yes | Not relevant |
| Same IP ranges on both sides | Not possible | Not possible | Possible |
| Typical question | "Two VPCs, cheap" | "100 VPCs" | "Offer a service to customers" |

## S3 storage classes

| Class | Shortest time you pay for | Smallest size you pay for | Get data back |
|---|---|---|---|
| Standard | None | None | At once |
| Intelligent-Tiering | None | None | At once |
| Express One Zone | None | None | At once, fastest, one zone |
| Standard-IA | 30 days | 128 KB | At once, with a fee |
| One Zone-IA | 30 days | 128 KB | At once, with a fee, one zone |
| Glacier Instant Retrieval | 90 days | 128 KB | At once, with a fee |
| Glacier Flexible Retrieval | 90 days | None, but 40 KB extra per object | Minutes to 12 hours |
| Glacier Deep Archive | 180 days | None, but 40 KB extra per object | Up to 12 hours, bulk up to 48 |

## Copies of a database

| | Multi-AZ instance | Multi-AZ cluster | Read replica |
|---|---|---|---|
| For | Failover | Failover and reading | Reading |
| Copies | 1 | 2 | Up to 15 (MySQL, MariaDB, PostgreSQL) |
| Can you read from it? | **No** | **Yes** | Yes |
| Takes over by itself | Yes | Yes | No, you promote it |
| Other region | **No** | **No** | Yes |

## Security group or network ACL

| | Security group | Network ACL |
|---|---|---|
| Protects | A network card | A subnet |
| Rules | Allow only | Allow and deny |
| Answer traffic | Allowed by itself | Needs its own rule |
| Order | All rules together | By number, first match wins |
| New one | Nothing in, everything out | Own ACL: nothing. Default ACL: everything |

## Test yourself

- [ ] Draw the IAM picture from memory
- [ ] Say which S3 classes have a 30, 90 and 180 day minimum
- [ ] Explain why a Multi-AZ instance doesn't make reading faster
- [ ] Name a case where only a network ACL helps

Sources: [policy evaluation](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html), [S3 classes](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html), [RDS Multi-AZ](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Concepts.MultiAZ.html), [network ACLs](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-network-acls.html).
