---
tags:
  - aws
description: "EBS snapshots: create consistent ones, restore them at full speed, copy to another Region or account, protect them, and find old ones that cost money."
---
# AWS EBS Snapshots

<div class="kb-summary">
A snapshot is a backup of a volume. Only changed blocks are stored, but each snapshot can be restored alone. It belongs to a Region, so it also survives the failure of a zone.

*Applies to: Amazon EBS · AWS CLI v2*
</div>

```d2
direction: right

v: "Volume\nzone a"
s1: "Snapshot 1\neverything"
s2: "Snapshot 2\nonly changes"
n: "New volume\nzone b"
r: "Copy in\nanother Region"

v -> s1
v -> s2
s2 -> n: "restore"
s2 -> r: "copy"
```

If you delete snapshot 1, AWS keeps the blocks that snapshot 2 still needs.

## Create

```bash
aws ec2 create-snapshot --volume-id <volume-id> --description "before update" \
  --tag-specifications 'ResourceType=snapshot,Tags=[{Key=Name,Value=web1-before-update},{Key=delete-after,Value=2027-01-31}]'

# All volumes of a server at the same moment
aws ec2 create-snapshots --instance-specification InstanceId=<instance-id> --description "before update"
aws ec2 wait snapshot-completed --snapshot-ids <snapshot-id>
```

The state of the **start** counts. You can continue to work while the status is `pending`.

A snapshot is like a computer that lost power. For databases, stop writing first, or use the backup of the database.

For regular backups, use [AWS Backup](../../backup/aws-backup/index.md) or Data Lifecycle Manager, not a script of your own.

## Restore

```bash
aws ec2 create-volume --snapshot-id <snapshot-id> --availability-zone eu-west-1a --volume-type gp3
aws ec2 attach-volume --volume-id <new-volume-id> --instance-id <instance-id> --device /dev/sdf
```

The new volume is available immediately, but **slow at first**, because each block is loaded from S3 when it's read for the first time. For databases, load everything before:

```bash
sudo fio --filename=/dev/nvme1n1 --rw=read --bs=1M --iodepth=32 --ioengine=libaio --direct=1 --name=init --readonly
```

Fast Snapshot Restore avoids this, but costs money for each hour, snapshot and zone.

For the root disk of a running server, `create-replace-root-volume-task` replaces it without a new instance.

## Copy and share

```bash
aws ec2 copy-snapshot --source-region eu-west-1 --region eu-central-1 \
  --source-snapshot-id <snapshot-id> --encrypted --kms-key-id <key-arn-in-the-target-region>

aws ec2 modify-snapshot-attribute --snapshot-id <snapshot-id> --attribute createVolumePermission \
  --operation-type add --user-ids <account-id>
```

If it's encrypted with `aws/ebs`, it can't be shared. Copy it with your own key first, and allow the other account to use the key.

## Protect

```bash
# Nobody may publish snapshots in this Region
aws ec2 enable-snapshot-block-public-access --state block-all-sharing

# Are some public already?
aws ec2 describe-snapshots --owner-ids self --restorable-by-user-ids all --query 'Snapshots[].SnapshotId'
```

- **Recycle Bin**: gives deleted snapshots back for a certain time. Needs a rule that existed before.
- **Snapshot Lock**: nobody can delete it until a date. Compliance mode can't be undone after the waiting time.

## Clean up

```bash
aws ec2 describe-snapshots --owner-ids self \
  --query 'sort_by(Snapshots,&StartTime)[].[StartTime,SnapshotId,VolumeSize,Description]' --output table | head -40
```

`VolumeSize` is the size of the volume, not the stored amount. Before you delete:

1. Is it used by an AMI? Then you get `currently in use by ami-…`. [Deregister the AMI](../../compute/amis/index.md#remove-old-ones) first.
2. Does the volume still exist? If not, this may be the only copy.
3. Are there legal rules for keeping it?

Snapshots that you rarely need can move to the archive tier. They have to stay there at least 90 days, and getting them back takes up to 72 hours. A complete copy is stored there, so it's only cheaper for some.

## Sources

- [EBS snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html)
- [Initialize volumes](https://docs.aws.amazon.com/ebs/latest/userguide/initalize-volume.html)
- [Archive snapshots](https://docs.aws.amazon.com/ebs/latest/userguide/snapshot-archive.html)

## See also

- [EBS](../ebs/index.md)
- [Backup vaults](../../backup/backup-vaults/index.md)
