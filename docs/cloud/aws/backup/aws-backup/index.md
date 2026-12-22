---
tags:
  - aws
description: "AWS Backup basics: parts and terms, the first setup with the CLI, permissions, what each service supports, restore, and costs."
---
# AWS Backup: Basics and Setup

<div class="kb-summary">
AWS Backup replaces separate scripts and schedules for EC2, EBS, RDS, DynamoDB, EFS, FSx, S3 and others. It only protects what you've turned on and selected, so check that first.

*Applies to: AWS Backup · AWS CLI v2*
</div>

```d2
direction: down

plan: "Backup plan" {
  rule: "Rule: every day at 03:00 UTC,\nkeep 35 days"
  sel: "Selection: tag backup=daily"
}
role: "IAM role"
job: "Backup job"
rp: "Recovery point\nin a vault"
new: "New resource"

plan -> job: "starts"
role -> job: "gives rights"
job -> rp: "creates"
rp -> new: "restore"
```

## Terms

| Term | Meaning |
|---|---|
| Backup plan | When a backup is made, how long it's kept, where it's copied |
| Selection | Which resources belong to the plan |
| Vault | Container for backups, with its own key and access rules |
| Recovery point | One backup |
| Job | One run: backup, copy or restore |

## First setup

```bash
export AWS_REGION=eu-west-1

# 1. Which services are turned on in this Region?
aws backup describe-region-settings

# 2. A vault with your own key
aws backup create-backup-vault --backup-vault-name prod \
  --encryption-key-arn <key-arn>

# 3. Test with one resource
aws backup start-backup-job --backup-vault-name prod \
  --resource-arn <resource-arn> \
  --iam-role-arn arn:aws:iam::<account-id>:role/service-role/AWSBackupDefaultServiceRole \
  --lifecycle DeleteAfterDays=7

# 4. Look at the result
aws backup describe-backup-job --backup-job-id <job-id>
```

Then create a [plan](../backup-plans/index.md).

The role `AWSBackupDefaultServiceRole` exists after you've used the console once. The settings in step 1 apply to **one Region and account**. A service that's turned off isn't backed up, even if the tag is right.

!!! note "Use your own KMS key"
    Some resources that are encrypted with an AWS managed key (such as `aws/ebs` or `aws/rds`) can't be copied to another account. You can't easily change the key later, so decide this at the beginning.

## Not every service can do everything

Copies to other accounts, cold storage, restoring to a point in time and restoring single files depend on the service. Look at the [table of features](https://docs.aws.amazon.com/aws-backup/latest/devguide/backup-feature-availability.html) before you promise something.

A snapshot of an EC2 instance is like a computer that lost power. For Windows, turn on VSS in the plan. For databases on EC2, also use the backup of the database itself.

## Restore

A restore always creates a **new** resource. It doesn't overwrite the old one.

```bash
aws backup list-recovery-points-by-resource --resource-arn <resource-arn>
aws backup get-recovery-point-restore-metadata --backup-vault-name prod --recovery-point-arn <recovery-point-arn>
```

The second command shows the settings of the original, such as subnet and instance type. The console fills them in for you, so it's the easier way in an emergency. Afterwards, change DNS or the application to the new resource. Practice this in a [restore test](../restore-testing/index.md).

## Who may do what?

- The people who run servers shouldn't be able to delete backups.
- Put a copy into an [account of its own](../backup-vaults/index.md#a-copy-in-another-account), with other administrators.
- `iam:PassRole` for the backup role lets somebody use its rights. Limit it.

## Costs

You pay for the stored data, copies between Regions, restores and tests. The first backup is complete, and later ones usually only contain changes. The largest surprises are plans that keep backups forever, and backups of deleted resources that nobody needs any more. These stay until their retention ends.

## Sources

- [AWS Backup: What is it?](https://docs.aws.amazon.com/aws-backup/latest/devguide/whatisbackup.html)
- [Encryption for backups](https://docs.aws.amazon.com/aws-backup/latest/devguide/encryption.html)
- [AWS CLI: backup](https://docs.aws.amazon.com/cli/latest/reference/backup/)

## See also

- [Backup plans](../backup-plans/index.md)
- [Backup vaults](../backup-vaults/index.md)
