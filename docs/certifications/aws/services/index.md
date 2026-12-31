---
tags:
  - aws
  - certifications
description: "AWS services for the exam: compute, network, security and management in short tables, with global and regional services."
---
# AWS Services Reference

<div class="kb-summary">
The AWS services from the exam, with the one fact that questions ask for.

*Applies to: AWS certifications, checked on 2026-12-31*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
g: "Global\nIAM, Route 53, CloudFront"
r: "Region\nVPC, S3, Lambda, DynamoDB"
z: "Zone\nsubnet, EC2, EBS, NAT gateway"
g -> r -> z
```

## Compute

| Service | Remember |
|---|---|
| EC2 | M and T for general use, C for CPU, R and X for memory, I and D for disks, P and G for GPU |
| Lambda | 15 minutes at most. One million requests per month are free |
| ECS and EKS | ECS is simpler, EKS is Kubernetes. Both can run on Fargate |
| Elastic Beanstalk | You bring the code, AWS builds the servers |
| Batch | Many jobs in a queue |
| Lightsail | Small server at a fixed price |

## Network

| Service | Remember |
|---|---|
| VPC | One region. A subnet is in one zone |
| Internet gateway | One per VPC |
| NAT gateway | Way out for private subnets. In a public subnet, one per zone |
| VPC endpoint | Reach S3 and other services without the internet |
| Direct Connect | Private line, not encrypted by itself |
| Site-to-Site VPN | Encrypted, over the internet, ready in minutes |
| Route 53 | Simple, weighted, latency, failover, geolocation, geoproximity, IP-based, multivalue |

## Security

| Service | Remember |
|---|---|
| IAM Identity Center | One sign-in for people and many accounts |
| KMS | Keys. AWS owned, AWS managed, or your own (customer managed) |
| Secrets Manager | Passwords that change by themselves. Costs per secret |
| Parameter Store | Settings and simple secrets. Standard ones are free |
| WAF | Filters web requests |
| Shield | Standard is free for everyone. Advanced costs 3,000 dollars per month, for a year |
| GuardDuty | Finds attacks |
| Inspector | Finds missing patches in EC2, containers and Lambda |
| Macie | Finds personal data in S3 |
| Security Hub | All findings in one place |
| Artifact | Audit reports of AWS |

## Management and cost

| Service | Remember |
|---|---|
| Organizations | Many accounts, one bill, SCPs |
| Control Tower | Builds a safe set of accounts |
| CloudFormation | Infrastructure from a file |
| Systems Manager | Commands, patches and sign-in without SSH |
| Config | How was it set up, and does it follow the rules? |
| Trusted Advisor | Six kinds of advice. All checks need Business Support+ or higher |
| Cost Explorer and Budgets | Look back, and get warned |

Storage and databases: [Practice Notes](../practice-notes/index.md).

Some services in old courses are **closed to new customers**, for example Snowball Edge, Cloud9, Forecast and Kendra. AWS has a [list](https://docs.aws.amazon.com/general/latest/gr/maintenance_services.html).

Sources: [service list for CLF-C02](https://docs.aws.amazon.com/aws-certification/latest/cloud-practitioner-02/clf-02-in-scope-services.html), [Route 53 policies](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html), [Shield prices](https://aws.amazon.com/shield/pricing/).
