---
tags:
  - aws
description: "AWS Backup jobs: states, a daily check with the CLI, alarms with EventBridge, and causes for expired, failed and missing backups and copies."
---
# AWS Backup Jobs

<div class="kb-summary">
Every backup, copy and restore is a job. Look for failed and expired ones every day, and also for resources that had no job at all.

*Applies to: AWS Backup · AWS CLI v2*
</div>

```d2
direction: right

c: "CREATED"
p: "PENDING"
r: "RUNNING"
ok: "COMPLETED"
f: "FAILED"
e: "EXPIRED"
a: "ABORTED"

c -> p -> r -> ok
r -> f: "error"
p -> e: "too late"
r -> e: "too slow"
r -> a: "stopped by hand"
```

## Daily check

```bash
SINCE=$(date -u -d '24 hours ago' +%Y-%m-%dT%H:%M:%SZ)       # on macOS: date -u -v-24H +…

for S in FAILED EXPIRED ABORTED PARTIAL; do
  aws backup list-backup-jobs --by-created-after "$SINCE" --by-state "$S" \
    --query 'BackupJobs[].[State,ResourceType,ResourceArn,StatusMessage]' --output text
done

aws backup list-copy-jobs --by-created-after "$SINCE" --by-state FAILED \
  --query 'CopyJobs[].[ResourceArn,StatusMessage]' --output text
```

An empty result is only good if there **were** jobs. Compare it with the number of `COMPLETED` ones, and look for old dates:

```bash
aws backup list-protected-resources --query 'sort_by(Results,&LastBackupTime)[:10].[LastBackupTime,ResourceArn]' --output table
```

A job can also be `COMPLETED` with a message, for example if VSS failed on Windows. Then the backup exists, but the applications weren't prepared.

## Alarm

Send events to an SNS topic with an EventBridge rule. The pattern:

```json
{
  "source": ["aws.backup"],
  "detail-type": ["Backup Job State Change", "Copy Job State Change"],
  "detail": { "state": ["FAILED", "EXPIRED", "ABORTED"] }
}
```

This doesn't report a job that was **never started**. For that, use the control "Last recovery point was created" in [Audit Manager](../backup-compliance/index.md).

## Expired

| Message | Solution |
|---|---|
| Did not complete within completion window | Make `CompletionWindowMinutes` longer |
| Another backup job for the same resource is already in progress | Two plans or rules overlap. Move one |
| Didn't start in time | Make the start window longer, or spread the plans over the night |

Some services have a time of their own in which nothing else may run. For RDS, keep the plan away from the maintenance window and the automatic backup window.

## Failed

| Cause | First step |
|---|---|
| Missing rights | Does the role have the policies for backup **and** for restore? S3 needs additional ones |
| Key | May the role use the KMS key? Is the key disabled? |
| Retention | Is it outside the limits of the [vault lock](../backup-vaults/index.md#vault-lock)? |
| Resource is gone | Remove it from the selection |
| S3 | Versioning must be turned on for the bucket |

## No job at all

1. Is the service turned on in this Region? `aws backup describe-region-settings`
2. Does the resource have the right tag, in the right spelling? Upper and lower case matter.
3. Is the plan in the **same** Region as the resource?
4. With a policy of the organization: do the vault and role exist in this account?

## Copies fail

| Cause | Solution |
|---|---|
| Resource uses an AWS managed key (`aws/ebs`, `aws/rds`) | It can't be copied to another account. Use your own key |
| Key policy | Allow the target account to use the source key |
| Target vault | Its access policy needs `backup:CopyIntoBackupVault` |
| Different organizations | Copies only work within one organization |
| "Source AMI not found in Region" | The target account uses **Allowed AMIs**. Add the source account to its list |
| Backup is in cold storage | It can't be copied to another account any more. Copy it before |

## Delete a backup

You can't delete an AMI or a snapshot from AWS Backup in EC2. Do it in the vault, and only after checking the date and the resource:

```bash
aws backup describe-recovery-point --backup-vault-name prod --recovery-point-arn <recovery-point-arn>
aws backup delete-recovery-point   --backup-vault-name prod --recovery-point-arn <recovery-point-arn>
```

This can't be undone. Normally, the retention does it by itself.

## Sources

- [Troubleshoot failed backup jobs](https://repost.aws/knowledge-center/backup-failed-job)
- [Expired backup jobs](https://repost.aws/knowledge-center/backup-jobs-in-expired-status)
- [AWS Backup events in EventBridge](https://docs.aws.amazon.com/aws-backup/latest/devguide/eventbridge.html)

## See also

- [Backup plans](../backup-plans/index.md)
- [Restore testing](../restore-testing/index.md)
