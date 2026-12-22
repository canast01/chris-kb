---
tags:
  - aws
description: "Amazon EBS: current volume types and limits, make a disk larger without downtime, find out why it's slow, and avoid costs for unused volumes."
---
# AWS EBS

<div class="kb-summary">
EBS volumes are the disks of EC2 instances. Use gp3 for almost everything. You can make a volume larger while it's in use, but never smaller.

*Applies to: Amazon EBS · AWS CLI v2 · Limits checked in December 2026*
</div>

```d2
direction: right

s: "Snapshot"
v: "1. Make the volume larger\nin AWS"
p: "2. Make the partition larger\ngrowpart"
f: "3. Make the file system larger\nxfs_growfs or resize2fs"
ok: "df -h shows\nthe new size"

s -> v -> p -> f -> ok
```

## Volume types

| Type | Size | Max. IOPS | Max. throughput | For |
|---|---|---|---|---|
| **gp3** | 64 TiB | 80,000 | 2,000 MiB/s | Almost everything |
| **gp3a** | 64 TiB | 80,000 | 2,000 MiB/s | The same, but you only pay for the storage that's **used** |
| gp2 | 16 TiB | 16,000 | 250 MiB/s | Old. Change it to gp3 |
| **io2** | 64 TiB | 256,000 | 4,000 MiB/s | Large databases, very short waiting times |
| io2a | 64 TiB | 256,000 | 4,000 MiB/s | Like io2, pay for used storage |
| st1, sc1 | 16 TiB | 500 / 250 | 500 / 250 MiB/s | Large files that are read in order. Not for booting |

Older articles still show 16 TiB and 16,000 IOPS for gp3. It always starts with 3,000 IOPS and 125 MiB/s, and you pay for more.

The instance type has a limit too. A fast volume on a small instance stays slow.

## Make a disk larger

```bash
aws ec2 create-snapshot --volume-id <volume-id> --description "before resize"
aws ec2 modify-volume --volume-id <volume-id> --size 200
aws ec2 describe-volumes-modifications --volume-ids <volume-id> --query 'VolumesModifications[].[ModificationState,Progress]'
```

Continue as soon as the state is `optimizing`. On Linux:

```bash
lsblk                                  # which disk, which partition?
sudo growpart /dev/nvme0n1 1           # disk and partition number, with a space
sudo xfs_growfs -d /                   # XFS
sudo resize2fs /dev/nvme0n1p1          # ext4
df -h /
```

On Windows, use **Disk Management > Rescan Disks**, and then **Extend Volume**.

- You can change a volume up to **four times in 24 hours**, and the change before must be `completed`.
- Boot disks over 2 TiB need GPT instead of MBR.
- To make it smaller, create a new volume and copy the data.

## Change gp2 to gp3

This works while the volume is in use:

```bash
aws ec2 describe-volumes --filters Name=volume-type,Values=gp2 \
  --query 'Volumes[].[VolumeId,Size,Iops,Attachments[0].InstanceId]' --output table
aws ec2 modify-volume --volume-id <volume-id> --volume-type gp3
```

Large gp2 volumes have more than 3,000 IOPS. Without your own values, AWS takes over the old speed, so check what you pay for afterwards.

## The disk is slow

1. In the server: `iostat -x 5`. Is the waiting time (`await`) high, and the queue long?
2. In CloudWatch: compare `VolumeReadOps` and `VolumeWriteOps` with the limit of the volume.
3. Is the **instance** the limit? The metrics `VolumeIOPSExceededCheck` and `InstanceEBSIOPSExceededCheck` show 1 if a limit was reached.
4. gp2, st1 and sc1 use credits. If `BurstBalance` is 0, they're slow.
5. A volume from a snapshot is slow at first. See [Snapshots](../ebs-snapshots/index.md#restore).

## Unused volumes

```bash
aws ec2 describe-volumes --filters Name=status,Values=available \
  --query 'Volumes[].[VolumeId,Size,VolumeType,CreateTime,Tags[?Key==`Name`]|[0].Value]' --output table
```

They cost the same as used ones. Ask the owner, make a snapshot, wait, and then delete.

## Encryption

```bash
aws ec2 enable-ebs-encryption-by-default                    # for this Region
aws ec2 describe-volumes --filters Name=encrypted,Values=false --query 'Volumes[].VolumeId' --output text
```

You can't encrypt an existing volume directly. Make a snapshot, copy it with encryption, create a new volume, and exchange it. If the KMS key is disabled or deleted, the volume can't be attached any more.

## Problems

| Problem | Solution |
|---|---|
| Can't be attached | The volume and instance must be in the same zone |
| Hangs in `detaching` | Unmount it in the server first. `--force` can destroy data |
| Hangs in `attaching` | Use another device name |
| Different device name in Linux | NVMe names can change after a restart. Use the UUID in `/etc/fstab`, with `nofail` |
| Status `impaired` | Look at `describe-volume-status`, and check the file system |

## Sources

- [Volume types](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volume-types.html)
- [Change a volume](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-modify-volume.html)
- [Make the file system larger](https://docs.aws.amazon.com/ebs/latest/userguide/recognize-expanded-volume-linux.html)

## See also

- [EBS snapshots](../ebs-snapshots/index.md)
- [EC2](../../compute/ec2/index.md)
