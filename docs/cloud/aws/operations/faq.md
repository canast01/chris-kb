---
tags:
  - aws
  - faq
  - operations
description: "Short answers to common AWS questions: Regions, stopping servers, backups, quotas, rights, costs, and updates without an interruption."
---
# AWS: Questions and Answers

<div class="kb-summary">
Short answers to questions that are asked again and again, with links to the full pages.

*Applies to: AWS*
</div>

```d2
direction: right

q: "Question"
a: "Short answer here"
p: "Page with the steps"

q -> a -> p
```

## General

### Why can't I see my server in the console?

Almost always, it's the wrong Region or the wrong account. Look at the top right. AWS Resource Explorer searches in all Regions.

### Do I still pay if the server is stopped?

Not for the server, but for its disks, snapshots and public IPv4 addresses that belong to you. RDS databases start again by themselves after 7 days.

### What's the difference between "stop", "reboot" and "terminate"?

*Reboot* keeps the same hardware. *Stop* and *start* move the server to other hardware, and an automatic public address changes. *Terminate* deletes the server, and usually its system disk too.

### Can I make a volume smaller?

No. Create a new, smaller one, and copy the files.

## Safety

### Does AWS make backups for me?

Only in a few services, such as the automatic backups of RDS. For servers, volumes and files, you need a [backup plan](../backup/backup-plans/index.md).

### Is Multi-AZ a backup?

No. It protects against the failure of a zone. If somebody deletes a table, it's gone in both zones at once.

### Can I get back one table of an RDS database?

Not directly. Restore the whole database to a new one, and copy the table. See [Database](backup-restore/index.md#database).

### I'm an administrator. Why do I get "Access Denied"?

A central rule (SCP), a policy of the resource, or a KMS key forbids it. See [Access Denied](../identity/iam-policies/index.md#access-denied).

## Operation

### How do I update servers without an interruption?

Create a new image, enter it in the launch template, and start an *instance refresh* of the [Auto Scaling group](../compute/auto-scaling/index.md). It replaces the servers one after the other.

### How do I log in without SSH?

With Session Manager. See [Log in](../compute/systems-manager/index.md#log-in).

### What does a "limit exceeded" message mean?

A quota of your account was reached. Ask for more in *Service Quotas*, and plan some days for it. See [Quotas and speed](../troubleshooting/known-issues.md#quotas-and-speed).

### Why is the bill higher than expected?

Often NAT gateways, data between zones, old snapshots, logs without an end date, and public IPv4 addresses. See [Why did it go up?](../cost/cost-explorer/index.md#why-did-it-go-up)

### Can AWS restart my server?

Yes, if the hardware has to be repaired. AWS tells you before in AWS Health. Stop and start it yourself at a time that suits you.

## Sources

- [EC2 states](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html)
- [Stop an RDS database](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_StopInstance.html)

## See also

- [Procedures](procedures/index.md)
- [Common problems](../troubleshooting/common-issues/index.md)
