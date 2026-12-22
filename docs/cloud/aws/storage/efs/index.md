---
tags:
  - aws
description: "Amazon EFS: mount it with encryption, choose the throughput mode, use access points, and solve mount timeouts, access errors and slow small files."
---
# AWS EFS

<div class="kb-summary">
EFS is an NFS share for Linux that grows by itself. Mount problems are nearly always a security group. If it's slow, it's usually many small files.

*Applies to: Amazon EFS · NFS 4.1 · amazon-efs-utils*
</div>

```d2
direction: right

a: "Server\nzone a"
b: "Server\nzone b"
ma: "Mount target\nzone a"
mb: "Mount target\nzone b"
e: "EFS file system"

a -> ma: "TCP 2049"
b -> mb: "TCP 2049"
ma -> e
mb -> e
```

## Mount it

```bash
sudo dnf install amazon-efs-utils                         # Amazon Linux
sudo mount -t efs -o tls <file-system-id>:/ /mnt/shared
df -hT /mnt/shared
```

Permanently, in `/etc/fstab`:

```text
<file-system-id>:/ /mnt/shared efs _netdev,tls,nofail 0 0
```

`_netdev` waits for the network, and `nofail` lets the server start even if EFS can't be reached. Test the line with `sudo mount -a` **before** the next restart.

The share looks endless (8 EiB in `df`). That's normal. You pay for what's stored.

## Doesn't mount

| Message | Cause |
|---|---|
| `Connection timed out` | The security group of the **mount target** has to allow TCP 2049 from the servers |
| `Failed to resolve …` | DNS in the VPC is off, or there's no mount target in this zone |
| `access denied by server` | The file system policy, or the role is missing `elasticfilesystem:ClientMount`. Add the option `iam` |
| `Permission denied` when writing | Linux rights: at the beginning, only `root` may write. `ClientWrite` is needed with IAM |

```bash
aws efs describe-mount-targets --file-system-id <file-system-id> \
  --query 'MountTargets[].[AvailabilityZoneName,IpAddress,LifeCycleState,MountTargetId]' --output table
aws efs describe-mount-target-security-groups --mount-target-id <mount-target-id>
nc -zv <mount-target-ip> 2049
```

The log of the mount helper is in `/var/log/amazon/efs/mount.log`. General help is on the [NFS page](../../../../networking/protocols/nfs/index.md).

## Throughput mode

| Mode | For |
|---|---|
| **Elastic** (recommended) | Changing or unknown load. You pay for the data you read and write |
| Provisioned | Constant high load |
| Bursting | Speed grows with the amount of stored data. Uses credits |

A small share with *Bursting* suddenly gets slow when `BurstCreditBalance` is 0. Change the mode:

```bash
aws efs update-file-system --file-system-id <file-system-id> --throughput-mode elastic
```

## Still slow

Each operation goes over the network and to several zones. Many small files, one after the other, are therefore always slow.

- Work with several processes at once. For copying, use `fpsync` or AWS DataSync instead of `cp -r`.
- Pack small files into an archive.
- Don't put program code, Git folders or databases on EFS. Use EBS.
- Look at the metric `PercentIOLimit`. Near 100, the file system has reached its limit for operations. *Elastic* allows the most.

## Access points

An access point gives an application its own folder and a fixed user. That's useful for containers and Lambda:

```bash
aws efs create-access-point --file-system-id <file-system-id> \
  --posix-user Uid=1001,Gid=1001 \
  --root-directory 'Path=/shop,CreationInfo={OwnerUid=1001,OwnerGid=1001,Permissions=750}'
sudo mount -t efs -o tls,accesspoint=<access-point-id> <file-system-id>:/ /mnt/shop
```

## Costs and protection

- **Lifecycle**: moves files that aren't read to *Infrequent Access* and *Archive*. Reading them costs a fee.
- **Backup**: turn on [AWS Backup](../../backup/aws-backup/index.md). There are no snapshots in EFS itself.
- **Replication**: a copy in another Region that can only be read, until you stop the replication.
- **Encryption** at rest can only be chosen when you create it.

## Sources

- [Performance of EFS](https://docs.aws.amazon.com/efs/latest/ug/performance.html)
- [Troubleshoot mounting](https://docs.aws.amazon.com/efs/latest/ug/troubleshooting-efs-mounting.html)
- [Access points](https://docs.aws.amazon.com/efs/latest/ug/efs-access-points.html)

## See also

- [FSx](../fsx/index.md)
- [Security groups](../../networking/security-groups/index.md)
