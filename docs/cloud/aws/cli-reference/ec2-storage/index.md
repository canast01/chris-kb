---
tags:
  - aws
description: "AWS CLI for volumes, snapshots and images: show disks, make them larger, create and restore snapshots, and find unused ones."
---
# EC2 Storage with the AWS CLI

<div class="kb-summary">
Volumes are the disks, snapshots are their backups, and an image (AMI) is a template for a server. A volume can only become larger, never smaller.

*Applies to: AWS CLI v2 · Amazon EBS*
</div>

```d2
direction: right

v: "Volume"
s: "Snapshot"
n: "New volume"
a: "Image (AMI)"
e: "New server"

v -> s: "create-snapshot"
s -> n: "create-volume"
v -> a: "create-image"
a -> e: "run-instances"
```

## Show

```bash
# Disks of a server
aws ec2 describe-volumes --filters Name=attachment.instance-id,Values=<instance-id> \
  --query 'Volumes[].[VolumeId,Size,VolumeType,Iops,Encrypted,Attachments[0].Device]' --output table

# My snapshots of a volume, newest last
aws ec2 describe-snapshots --owner-ids self --filters Name=volume-id,Values=<volume-id> \
  --query 'sort_by(Snapshots,&StartTime)[].[SnapshotId,StartTime,State,Progress,Description]' --output table
```

Without `--owner-ids self`, you see thousands of public snapshots of others.

## Make a volume larger

```bash
aws ec2 create-snapshot --volume-id <volume-id> --description "before resize"
aws ec2 modify-volume --volume-id <volume-id> --size 200
aws ec2 describe-volumes-modifications --volume-ids <volume-id> --query 'VolumesModifications[].[ModificationState,Progress]'
```

From the state `optimizing` on, extend the partition and the file system in the server:

```bash
lsblk
sudo growpart /dev/nvme0n1 1
sudo xfs_growfs -d /          # XFS
sudo resize2fs /dev/nvme0n1p1 # ext4
```

## Snapshot and restore

```bash
aws ec2 create-snapshots --instance-specification InstanceId=<instance-id> --description "before update" --copy-tags-from-source volume

aws ec2 create-volume --snapshot-id <snapshot-id> --availability-zone <zone-of-the-server> --volume-type gp3 \
  --tag-specifications 'ResourceType=volume,Tags=[{Key=owner,Value=team-shop}]'
aws ec2 attach-volume --volume-id <new-volume-id> --instance-id <instance-id> --device /dev/sdf
```

`create-snapshots` takes all disks of a server at the same moment. The volume has to be in the **same zone** as the server.

## Image of a server

```bash
aws ec2 create-image --instance-id <instance-id> --name "web-2026-12-22" --no-reboot
aws ec2 wait image-available --image-ids <image-id>
```

`--no-reboot` avoids the restart, but files that are open may be incomplete. For databases, use their own backup.

## Find unused ones

```bash
aws ec2 describe-volumes --filters Name=status,Values=available --query 'Volumes[].[VolumeId,Size,CreateTime]' --output table
aws ec2 describe-images --owners self --query 'sort_by(Images,&CreationDate)[].[ImageId,Name,CreationDate]' --output table
```

An unused volume can be the only copy of old data. Ask the owner, create a snapshot, and only then delete it.

## Errors

| Message | Meaning |
|---|---|
| `VolumeInUse` | It's still attached. Unmount it in the server first |
| `InvalidVolume.ZoneMismatch` | Volume and server are in different zones |
| `InvalidSnapshot.InUse` | An image uses this snapshot |
| `VolumeModificationRateExceeded` | Changed too often. Wait |
| `IncorrectState` on attaching | The volume isn't `available` yet |

## Sources

- [Larger volumes](https://docs.aws.amazon.com/ebs/latest/userguide/requesting-ebs-volume-modifications.html)
- [Extend the file system](https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html)

## See also

- [EBS](../../storage/ebs/index.md)
- [EBS snapshots](../../storage/ebs-snapshots/index.md)
