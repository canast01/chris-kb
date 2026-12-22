---
tags:
  - aws
description: "AWS Backup restore testing: a weekly plan with the CLI, check the restored resource automatically, report the result, limits and costs."
---
# AWS Restore Testing

<div class="kb-summary">
AWS Backup can restore backups on a schedule, measure the time, and delete the copy again. Add a check of your own, because "restored" doesn't mean "the application works".

*Applies to: AWS Backup · AWS CLI v2*
</div>

```d2
shape: sequence_diagram

p: "Restore testing plan"
b: "AWS Backup"
n: "Restored copy"
c: "Your check (Lambda)"

p -> b: "every Monday"
b -> n: "restore a recovery point"
b -> c: "event: restore completed"
c -> n: "does it start? is the data there?"
c -> b: "SUCCESSFUL or FAILED"
b -> n: "delete the copy"
```

## Create a plan

`test-plan.json`:

```json
{
  "RestoreTestingPlanName": "weekly_prod",
  "ScheduleExpression": "cron(0 6 ? * MON *)",
  "StartWindowHours": 4,
  "RecoveryPointSelection": {
    "Algorithm": "LATEST_WITHIN_WINDOW",
    "IncludeVaults": ["arn:aws:backup:eu-west-1:<account-id>:backup-vault:prod"],
    "RecoveryPointTypes": ["SNAPSHOT"],
    "SelectionWindowDays": 7
  }
}
```

`test-selection.json`:

```json
{
  "RestoreTestingSelectionName": "ec2_critical",
  "ProtectedResourceType": "EC2",
  "IamRoleArn": "arn:aws:iam::<account-id>:role/service-role/AWSBackupDefaultServiceRole",
  "ProtectedResourceArns": ["*"],
  "ProtectedResourceConditions": {
    "StringEquals": [ { "Key": "restore-test", "Value": "yes" } ]
  },
  "RestoreMetadataOverrides": { "subnetId": "<isolated-subnet-id>" },
  "ValidationWindowHours": 4
}
```

```bash
aws backup create-restore-testing-plan --restore-testing-plan file://test-plan.json
aws backup create-restore-testing-selection --restore-testing-plan-name weekly_prod \
  --restore-testing-selection file://test-selection.json
```

| Setting | Meaning |
|---|---|
| `LATEST_WITHIN_WINDOW` | The newest backup of the last days |
| `RANDOM_WITHIN_WINDOW` | Any backup in this time. Good to test older ones now and then |
| `SelectionWindowDays` | 1 to 365 days, normally 30 |
| `ValidationWindowHours` | How long the copy stays for your check: 0 to 168 hours |

!!! danger "The copy must not reach production"
    A restored server starts with the same programs as the original. It can send emails, process orders or join the cluster. Use a subnet **without** a connection to production and a closed security group (`securityGroupIds`). Don't set `iamInstanceProfileName` to `UseBackedUpValue`, otherwise the copy gets the rights of the original. The [list of settings](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing-inferred-metadata.html) shows what you can change for each service.

## Check the copy

An EventBridge rule for finished restore jobs starts a Lambda function:

```json
{
  "source": ["aws.backup"],
  "detail-type": ["Restore Job State Change"],
  "detail": { "status": ["COMPLETED"] }
}
```

The function tests something that shows real use, for example whether the web page answers, or how new the last order in the database is. Then it reports the result:

```bash
aws backup put-restore-validation-result --restore-job-id <job-id> \
  --validation-status SUCCESSFUL --validation-status-message "Web page OK, last order from yesterday"
```

After that, or when the time is over, AWS Backup deletes the copy.

## Look at the results

```bash
aws backup list-restore-jobs --by-restore-testing-plan-arn <plan-arn> \
  --query 'RestoreJobs[].[Status,ValidationStatus,ResourceType,CreationDate,CompletionDate]' --output table
```

Compare the time with your [recovery target](../../../../backup/dr-operations/dr-design/index.md) (RTO). Remember that DNS, tests and decisions need time as well.

Also look for copies that weren't deleted. They cost money.

## What this doesn't test

- Several systems that need each other, in the right order
- Whether people know what to do
- The loss of an account or a Region

For this, do a real [recovery test](../../../../backup/dr-operations/recovery-testing/index.md) at least once a year.

## Costs and limits

You pay for each test and for the copy while it exists. Start with the most important systems. There's a limit for the number of restores at the same time for each service, so spread large plans, or make the start window longer.

## Sources

- [Restore testing](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html)
- [Validation of restore tests](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing-validation.html)
- [AWS Storage Blog: Restore testing](https://aws.amazon.com/blogs/storage/implementing-restore-testing-for-recovery-validation-using-aws-backup/)

## See also

- [Backup jobs](../backup-jobs/index.md)
- [Backup compliance](../backup-compliance/index.md)
