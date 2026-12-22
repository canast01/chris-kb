---
tags:
  - aws
  - security
description: "AWS Security Hub and Security Hub CSPM: the difference, turn them on for all accounts, work through findings, exceptions, and rules that sort by themselves."
---
# AWS Security Hub

<div class="kb-summary">
There are two services with almost the same name. **Security Hub CSPM** checks your settings against standards. **Security Hub** collects all findings and shows which risks are the most urgent. AWS recommends using both.

*Applies to: AWS Security Hub · AWS Security Hub CSPM · AWS CLI v2*
</div>

```d2
direction: right

c: "Security Hub CSPM\nunsafe settings"
g: "GuardDuty\nattacks"
i: "Inspector\nknown holes"
m: "Macie\nsensitive data"
h: "Security Hub\nconnects the findings"
t: "Ticket\nJira, ServiceNow"

c -> h
g -> h
i -> h
m -> h
h -> t
```

## Before you begin

- **AWS Config** has to record the resources. Otherwise the checks of CSPM have nothing to look at.
- Choose the security account as the *delegated administrator*, and one Region where all findings come together.

## Turn it on

Use *central configuration* in the security account, so new accounts get the same settings. Start with one standard: **AWS Foundational Security Best Practices**. Add CIS, PCI DSS or NIST only if you need them for an audit.

```bash
aws securityhub get-enabled-standards --query 'StandardsSubscriptions[].[StandardsArn,StandardsStatus]' --output table
```

Commands with `securityhub` partly belong to CSPM. The commands of the new Security Hub have `v2` in their names.

## The most important findings

```bash
aws securityhub get-findings --max-items 50 --filters '{
  "SeverityLabel":[{"Value":"CRITICAL","Comparison":"EQUALS"},{"Value":"HIGH","Comparison":"EQUALS"}],
  "WorkflowStatus":[{"Value":"NEW","Comparison":"EQUALS"}],
  "RecordState":[{"Value":"ACTIVE","Comparison":"EQUALS"}]}' \
  --query 'Findings[].[Severity.Label,AwsAccountId,Compliance.SecurityControlId,Title,Resources[0].Id]' --output table
```

Typical first ones:

| Control | Meaning | Help |
|---|---|---|
| `IAM.6` | Root user without a hardware MFA | [IAM](../../identity/iam/index.md#a-new-account) |
| `EC2.19` | Risky ports open to everybody | [Security groups](../../networking/security-groups/index.md#open-to-the-whole-internet) |
| `S3.8` | Public access to buckets isn't blocked | [S3](../../storage/s3/index.md) |
| `EC2.1` | Snapshots are public | [EBS snapshots](../../storage/ebs-snapshots/index.md) |
| `EC2.8` | Servers allow the old metadata service (IMDSv1) | [EC2](../../compute/ec2/index.md) |

Each control has a page with the steps for the solution.

## Work with findings

| Status | Meaning |
|---|---|
| `NEW` | Nobody has looked at it |
| `NOTIFIED` | The owner knows. Ticket number in the note |
| `SUPPRESSED` | Accepted, with a reason |
| `RESOLVED` | Done |

For findings of CSPM: after the correction, the next check sets the finding to `PASSED`. That can take up to a day.

- Send findings to the **owner** of the resource, not to a central mailbox.
- Use *automation rules*: lower the severity in test accounts, raise it for important systems.
- Turn off a control for all accounts if it never fits. For one resource, suppress only this finding.

## A check shows nothing

| Problem | Cause |
|---|---|
| No data, or `WARNING` | Config doesn't record this resource type, or isn't on in this Region |
| An account is missing | It isn't a member, or this Region isn't on |
| Finding for something that was deleted | It's archived by itself after some time |
| The score is too good | Look at how many controls are turned off |

## Costs

You pay for the number of checks. Checks for worldwide resources such as IAM are only needed in one Region. Turn them off in the others.

## Sources

- [The two services](https://docs.aws.amazon.com/securityhub/latest/userguide/what-are-securityhub-services.html)
- [All controls](https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-controls-reference.html)
- [Recommendations](https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-v2-recommendations.html)

## See also

- [Compliance review](../../governance/compliance-review/index.md)
- [GuardDuty](../guardduty/index.md)
