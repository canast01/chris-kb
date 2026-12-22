---
tags:
  - aws
  - operations
description: "Restore in AWS step by step: a server from its image, a single file from a snapshot, an RDS database to a point in time, and deleted S3 files."
---
# AWS: Backup and Restore

<div class="kb-summary">
Always restore **next to** the damaged system, never over it. Check the data, and only then switch over. How to plan backups is in the [Backup section](../../backup/index.md).

*Applies to: Amazon EC2, EBS, RDS, S3 · AWS Backup · AWS CLI v2*
</div>

```d2
direction: right

s: "Stop writing\nto the old system"
f: "Find the right time\nbefore the damage"
r: "Restore\nas a new system"
c: "Check the data"
w: "Switch over\nname, load balancer"

s -> f -> r -> c -> w
```

## Before you begin

- **When** did the damage happen? Choose a backup from before.
- After an attack, first talk to the security team. The backup could contain the attacker's program too.
- Write down the settings of the old system: security groups, role, parameter group and tags.

## Which way?

| Lost | Way |
|---|---|
| Whole server | [Image or AWS Backup](#whole-server) |
| Some files on a server | [Snapshot as a second disk](#single-files-from-a-snapshot) |
| Rows or tables in a database | [Point in time, then copy the table](#database) |
| File in S3 | [Version](#file-in-s3) |
| File in FSx for Windows | *Previous Versions* in Windows Explorer |

## Whole server

With AWS Backup, use the console: **Backup vaults > recovery point > Restore**. It suggests the old settings. Choose the subnet, the security groups and the role. For the command line, first get the settings that the backup knows:

```bash
aws backup list-recovery-points-by-resource --resource-arn <resource-arn> \
  --query 'RecoveryPoints[].[CreationDate,Status,BackupVaultName,RecoveryPointArn]' --output table
aws backup get-recovery-point-restore-metadata --backup-vault-name <vault> --recovery-point-arn <arn> --query RestoreMetadata > restore.json
# Change restore.json (for example the subnet), then:
aws backup start-restore-job --recovery-point-arn <arn> --iam-role-arn <restore-role-arn> --metadata file://restore.json
aws backup describe-restore-job --restore-job-id <job-id> --query '[Status,StatusMessage,CreatedResourceArn]'
```

The new server has another private address. A Windows server that belongs to a domain shouldn't run at the same time as the old one.

## Single files from a snapshot

1. Create a volume from the snapshot, **in the zone of the server**. See [Snapshot and restore](../../cli-reference/ec2-storage/index.md#snapshot-and-restore).
2. Attach it as an additional disk.
3. Mount it so that nothing can be changed:

```bash
lsblk -f
sudo mkdir -p /mnt/restore
sudo mount -o ro,nouuid /dev/nvme1n1p1 /mnt/restore     # XFS
sudo mount -o ro,noload /dev/nvme1n1p1 /mnt/restore     # ext4
```

`nouuid` is needed because the copy has the same ID as the original disk. The first access is slow, as the data comes from S3.

4. Copy the files, then unmount, detach and delete the volume.

## Database

```bash
# Until which time is it possible? About 5 minutes ago is normal
aws rds describe-db-instances --db-instance-identifier shop --query 'DBInstances[].[LatestRestorableTime,BackupRetentionPeriod]'

aws rds restore-db-instance-to-point-in-time --source-db-instance-identifier shop --target-db-instance-identifier shop-restore \
  --restore-time 2026-12-22T09:55:00Z --db-subnet-group-name <subnet-group> \
  --vpc-security-group-ids <group-id> --db-parameter-group-name <parameter-group>
aws rds wait db-instance-available --db-instance-identifier shop-restore
```

- The time is in **UTC**.
- It's always a **new** database with a new name. Without the last options, it gets default settings.
- For a single table: export it from the restored database with `pg_dump -t` or `mysqldump`, and import it into the old one.
- For everything: rename the old one to `shop-old`, and the new one to `shop`. Then programs don't need a new address.

Don't delete the old database. Its automatic backups can be deleted with it.

## File in S3

See [Bring back a deleted file](../../cli-reference/s3/index.md#bring-back-a-deleted-file). To get back an older version, copy it over the current one:

```bash
aws s3api copy-object --bucket <bucket> --key reports/jan.csv --copy-source '<bucket>/reports/jan.csv?versionId=<version-id>'
```

Without versioning and without a backup, a deleted file is gone.

## Verify

- The number of rows or files is right, and the newest entry has the expected time.
- The application works with the restored system.
- The restored system is in the backup plan and in monitoring.

## Sources

- [Restore with AWS Backup](https://docs.aws.amazon.com/aws-backup/latest/devguide/restoring-a-backup.html)
- [Point in time for RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html)
- [S3 versions](https://docs.aws.amazon.com/AmazonS3/latest/userguide/RestoringPreviousVersions.html)

## See also

- [Restore testing](../../backup/restore-testing/index.md)
- [EBS snapshots](../../storage/ebs-snapshots/index.md)
