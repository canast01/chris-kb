---
tags:
  - aws
description: "AWS Backup plans: a complete example with daily and monthly rules, copies, selection by tag, time windows, cold storage and policies for all accounts."
---
# AWS Backup Plans

<div class="kb-summary">
A plan has rules (when, how long, where) and a selection (what). Select by tag, so that new resources are protected without changing the plan.

*Applies to: AWS Backup · AWS CLI v2*
</div>

```d2
direction: right

s: "Scheduled\n03:00 UTC"
w1: "Start window\nmust begin by 04:00"
w2: "Completion window\nmust be done by 11:00"
ok: "COMPLETED"
ex: "EXPIRED"

s -> w1 -> w2 -> ok
w1 -> ex: "didn't start"
w2 -> ex: "took too long"
```

## Example

`plan.json`: daily backups for 35 days, monthly ones for a year, and a daily copy in another account.

```json
{
  "BackupPlanName": "prod",
  "Rules": [
    {
      "RuleName": "daily",
      "TargetBackupVaultName": "prod",
      "ScheduleExpression": "cron(0 3 * * ? *)",
      "StartWindowMinutes": 60,
      "CompletionWindowMinutes": 480,
      "Lifecycle": { "DeleteAfterDays": 35 },
      "CopyActions": [
        {
          "DestinationBackupVaultArn": "arn:aws:backup:eu-west-1:<backup-account-id>:backup-vault:prod-copy",
          "Lifecycle": { "DeleteAfterDays": 35 }
        }
      ]
    },
    {
      "RuleName": "monthly",
      "TargetBackupVaultName": "prod",
      "ScheduleExpression": "cron(0 5 1 * ? *)",
      "StartWindowMinutes": 60,
      "CompletionWindowMinutes": 480,
      "Lifecycle": { "MoveToColdStorageAfterDays": 30, "DeleteAfterDays": 365 }
    }
  ]
}
```

`selection.json`:

```json
{
  "SelectionName": "by-tag",
  "IamRoleArn": "arn:aws:iam::<account-id>:role/service-role/AWSBackupDefaultServiceRole",
  "ListOfTags": [
    { "ConditionType": "STRINGEQUALS", "ConditionKey": "backup", "ConditionValue": "daily" }
  ]
}
```

```bash
aws backup create-backup-plan --backup-plan file://plan.json
aws backup create-backup-selection --backup-plan-id <plan-id> --backup-selection file://selection.json
```

## Settings

| Setting | Note |
|---|---|
| Schedule | In UTC, unless you set `ScheduleExpressionTimezone` |
| Start window | How late the job may begin. Afterwards, it's `EXPIRED` |
| Completion window | How long it may take. A first backup takes much longer, so be generous |
| Cold storage | Cheaper, but at least 90 days. So `DeleteAfterDays` must be at least 90 days more. Only some services can do it, and others ignore the setting |
| Continuous backup | Restore to a point in time, for services such as RDS and S3 |
| No retention set | Backups are kept **forever**. Always set `DeleteAfterDays` |

Changes to a plan only affect **new** backups. Existing ones keep their old retention.

!!! warning "Several tags mean OR"
    In `ListOfTags`, a resource is selected if **one** of the tags matches. If all have to match, use `Conditions` instead.

## Is everything protected?

A forgotten tag is the most common gap. Compare the lists:

```bash
# All resources that AWS Backup has ever protected
aws backup list-protected-resources --query 'Results[].[ResourceType,ResourceArn,LastBackupTime]' --output table

# Instances without the tag
aws ec2 describe-instances --query 'Reservations[].Instances[?!not_null(Tags[?Key==`backup`].Value | [0])].InstanceId' --output text
```

A [control in Audit Manager](../backup-compliance/index.md) does this check all the time. You can also refuse new resources without the tag. See [Tagging](../../governance/tagging-standards/index.md).

## The same plan for all accounts

With AWS Organizations, write a **backup policy** in the management account. It creates the plan in every account of an organizational unit. The vault and the role aren't created with it: they must already exist in each account **with the same name**, or no jobs start.

## Sources

- [Backup plan options](https://docs.aws.amazon.com/aws-backup/latest/devguide/plan-options-and-configuration.html)
- [Create a plan with the CLI](https://repost.aws/knowledge-center/aws-backup-cli-create-plan-run-job)
- [Assign resources](https://docs.aws.amazon.com/aws-backup/latest/devguide/assigning-resources.html)

## See also

- [Backup vaults](../backup-vaults/index.md)
- [Backup jobs](../backup-jobs/index.md)
