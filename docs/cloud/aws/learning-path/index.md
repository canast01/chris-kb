---
tags:
  - aws
  - learning-path
description: "Learn AWS in five steps: accounts and networks, first server, daily work, security, and troubleshooting, with something to try in each step."
---
# AWS: Learning Path

<div class="kb-summary">
Five steps, in the order in which the knowledge builds up. Do the exercise at the end of each step in a test account. Reading alone isn't enough.

*Applies to: AWS*
</div>

```d2
direction: right

a: "1. Basics\naccounts, Regions, rights"
b: "2. First server\nand network"
c: "3. Daily work\nalarms, backup, cost"
d: "4. Security"
e: "5. Find problems"

a -> b -> c -> d -> e
```

## Before you start

Use an own account for learning, with MFA for the root user and a [budget](../cost/budgets/index.md) of a few dollars. Delete everything after each exercise. NAT gateways, load balancers and databases cost money every hour.

## Step 1: Basics

Read [How it works](../architecture/how-it-works/index.md), [IAM policies](../identity/iam-policies/index.md) and [IAM roles](../identity/iam-roles/index.md).

- A Region has several zones. One zone can fail.
- An explicit *Deny* always wins.
- Roles give temporary rights, and are better than access keys.

**Exercise:** create a role that can only read one bucket. Test that everything else is refused.

## Step 2: First server and network

Read [VPC](../networking/vpc/index.md), [Subnets](../networking/subnets/index.md), [Security groups](../networking/security-groups/index.md) and [EC2](../compute/ec2/index.md).

- A subnet is public if its route table leads to an internet gateway.
- The first address range of a VPC can't be changed later. You can only add more ranges.
- Security groups remember connections. Network ACLs don't.

**Exercise:** start a server in a private subnet, and log in with [Session Manager](../compute/systems-manager/index.md#log-in). Then build the same again with [CloudFormation](../cli-reference/cloudformation/index.md) or Terraform.

## Step 3: Daily work

Read [Health checks](../operations/health-checks/index.md), [CloudWatch alarms](../monitoring/cloudwatch-alarms/index.md), [Backup plans](../backup/backup-plans/index.md) and [Cost Explorer](../cost/cost-explorer/index.md).

**Exercise:** create an alarm that really sends a mail. Then delete a file on your server, and [get it back from a snapshot](../operations/backup-restore/index.md#single-files-from-a-snapshot).

## Step 4: Security

Read [Authentication](../security/authentication/index.md), [Encryption](../security/encryption/index.md), [Hardening](../security/hardening/index.md) and [GuardDuty](../security/guardduty/index.md).

**Exercise:** create GuardDuty test findings, and follow one of them until you know which resource is affected.

## Step 5: Find problems

Read [A connection fails](../networking/index.md#a-connection-fails), [Diagnostics](../troubleshooting/diagnostics/index.md) and [Common problems](../troubleshooting/common-issues/index.md).

**Exercise:** ask a colleague to break something in your test network. Find it only with Reachability Analyzer, flow logs and CloudTrail.

## You know enough when you can

- [ ] explain why a request is refused, although the policy allows it
- [ ] build a network with two zones without a guide
- [ ] restore a server and a database, and say how long it takes
- [ ] say what costs the most in your account

## See also

- [Set up a new organization](../deploy/index.md)
- [Design standards](../architecture/design-standards/index.md)
