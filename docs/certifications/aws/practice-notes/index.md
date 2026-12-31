---
tags:
  - aws
  - certifications
description: "AWS practice notes: which service fits which exam question, for compute, storage, databases and messages, with typical trigger words."
---
# AWS Practice Notes

<div class="kb-summary">
Read the question, find the key words, and know the service.

*Applies to: AWS certifications, checked on 2026-12-31*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Where should\nthe code run?"
l: "Lambda"
f: "ECS or EKS\non Fargate"
e: "EC2"
q -> l: "short jobs,\nup to 15 minutes"
q -> f: "containers,\nno servers to manage"
q -> e: "own system, licence\nor special hardware"
```

## Words in the question

| The question says | Think of |
|---|---|
| "Least operational effort" | A managed or serverless service |
| "Most cost-effective", work can stop at any time | Spot |
| "Most cost-effective", runs all the time for a year or more | Savings Plans or Reserved Instances |
| "Survives the loss of a zone" | Load balancer, Auto Scaling, Multi-AZ database |
| "Decouple" | SQS |
| "Send one event to many receivers" | SNS or EventBridge |
| "Fast for users in many countries" | CloudFront |
| "Fixed IP addresses for many countries" | Global Accelerator |
| "Steady private connection to the data centre" | Direct Connect, with a VPN as backup |
| "Who did this?" | CloudTrail |
| "Block one IP address" | Network ACL or WAF, never a security group |

## Storage

| Service | Type | Use it for |
|---|---|---|
| S3 | Objects | Files, backups, websites, data lakes |
| EBS | Disk for EC2, in one zone | System disks, databases |
| EFS | NFS, for many Linux servers | Shared files |
| FSx for Windows | SMB with Active Directory | Windows shares |
| FSx for NetApp ONTAP | NFS, SMB and iSCSI | Moving from NetApp |
| FSx for Lustre | Very fast files | Science, video, AI training |

## Databases

| Data | Service |
|---|---|
| Classic tables, known engine | RDS |
| MySQL or PostgreSQL with more speed and copies | Aurora |
| Key and value, any size, a few milliseconds | DynamoDB |
| Cache in memory | ElastiCache (Valkey, Redis OSS or Memcached) |
| Reports over very much data | Redshift |
| Relations, such as friends of friends | Neptune |
| Ask questions directly on files in S3 | Athena |

## Pairs

- **ALB or NLB:** ALB understands HTTP and paths. NLB works with TCP and UDP and has fixed IP addresses.
- **SQS or SNS:** receivers *fetch* messages from SQS. SNS *pushes* them.
- **CloudWatch or CloudTrail:** CloudWatch shows how it runs, CloudTrail shows who changed it.
- **S3 bucket policy or ACL:** use the policy. ACLs are switched off in new buckets.

More pairs with tables: [Weak Areas](../weak-areas/index.md).

Sources: [choosing compute](https://docs.aws.amazon.com/decision-guides/latest/compute-on-aws-how-to-choose/choosing-aws-compute-service.html), [choosing storage](https://docs.aws.amazon.com/decision-guides/latest/storage-on-aws-how-to-choose/choosing-aws-storage-service.html), [choosing a database](https://docs.aws.amazon.com/decision-guides/latest/databases-on-aws-how-to-choose/databases-on-aws-how-to-choose.html).
