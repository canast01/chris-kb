---
tags:
  - aws
description: "AWS Backup Audit Manager: controls that find unprotected resources, daily reports to S3, what it needs, and what it doesn't check."
---
# AWS Backup Compliance

<div class="kb-summary">
AWS Backup Audit Manager checks your rules all the time: is everything backed up, long enough, encrypted and protected from deletion? It writes a report every day.

*Applies to: AWS Backup Audit Manager · AWS Config*
</div>

```d2
direction: right

c: "AWS Config\nrecords resources"
f: "Framework\nyour controls"
r: "Compliant or\nnon-compliant"
s: "Daily report\nin S3"
t: "Ticket for\neach gap"

c -> f -> r -> s
r -> t
```

## Before you start

Resource tracking with **AWS Config** has to be on in every Region that you want to check. It costs money for each recorded change. See [AWS Config](../../governance/aws-config/index.md).

## Controls

| Control | Question |
|---|---|
| Backup resources are included in at least one backup plan | Has something been forgotten? |
| Backup plan has minimum frequency and minimum retention | Often enough, long enough? (Default: 1 day, 35 days) |
| Last recovery point was created | Is there really a recent backup? |
| Vaults prevent manual deletion of recovery points | Can somebody delete them? |
| Recovery points are encrypted | Encrypted? |
| Resources are in a backup plan with an AWS Backup Vault Lock | Locked? |
| Cross-Region / cross-account backup copy is scheduled | Is there a second copy? |
| Restore time for resources meet target | Was the [restore test](../restore-testing/index.md) fast enough? |

Start with the first and the third. They find the most dangerous gaps: a resource without a plan, and a plan that doesn't work.

Create a framework in the console under **Backup Audit Manager > Frameworks**. Limit a control to a tag such as `environment=production`, otherwise test systems fill the list.

!!! note "Stopped resources aren't checked"
    Only active resources count. A stopped EC2 instance doesn't appear, even if it has no backup.

## Results

```bash
aws backup list-frameworks --query 'Frameworks[].[FrameworkName,DeploymentStatus]' --output table
aws backup describe-framework --framework-name <name>
```

In the console, open a control to see each non-compliant resource in AWS Config.

## Reports

A report plan writes a file to an S3 bucket every 24 hours. There are two kinds: **jobs** (backup, copy, restore) and **compliance** (controls and resources). From the management account, one report can cover all accounts and Regions.

```bash
aws backup list-report-plans --query 'ReportPlans[].[ReportPlanName,DeploymentStatus,LastSuccessfulExecutionTime]' --output table
aws backup start-report-job --report-plan-name <name>
```

The bucket needs a policy that allows AWS Backup to write. For auditors, use a bucket in another account with versioning and Object Lock, so nobody can change reports later.

## What to show an auditor

| Question | Evidence |
|---|---|
| Are all important systems backed up? | Compliance report |
| Did the backups work? | Job report, and tickets for the failures |
| Can you restore them? | Restore tests with a validation result |
| Can an administrator delete them? | Vault lock, and access policy of the backup account |
| Who changed the rules? | [CloudTrail](../../monitoring/cloudtrail/index.md) |

A framework that's completely green only proves your **own** rules. It doesn't replace the question of whether these rules fit the law and the business.

## Sources

- [AWS Backup Audit Manager](https://docs.aws.amazon.com/aws-backup/latest/devguide/aws-backup-audit-manager.html)
- [Choosing your controls](https://docs.aws.amazon.com/aws-backup/latest/devguide/choosing-controls.html)

## See also

- [Backup vaults](../backup-vaults/index.md)
- [Compliance review](../../governance/compliance-review/index.md)
