---
tags:
  - aws
description: "Amazon FSx: choose between Windows, ONTAP, OpenZFS and Lustre, daily checks, more storage, and what to do if the state is Misconfigured."
---
# AWS FSx

<div class="kb-summary">
FSx offers four well-known file systems as a service. AWS takes care of the servers. You take care of the size, the speed, the network and Active Directory.

*Applies to: Amazon FSx for Windows File Server, NetApp ONTAP, OpenZFS and Lustre*
</div>

```d2
direction: right

q: "What do you need?"
w: "Windows File Server\nSMB"
n: "NetApp ONTAP\nSMB, NFS, iSCSI, NVMe"
z: "OpenZFS\nNFS"
l: "Lustre\nvery fast computing"

q -> w: "Windows shares\nwith Active Directory"
q -> n: "Windows and Linux,\nor NetApp today"
q -> z: "Linux, small files,\nfast answers"
q -> l: "Machine learning,\nsimulation, with S3"
```

## Compare

| | Windows | ONTAP | OpenZFS | Lustre |
|---|---|---|---|---|
| Protocol | SMB | SMB, NFS, iSCSI, NVMe over TCP | NFS | Lustre client |
| Two zones possible | Yes | Yes | Yes | No |
| Cold data gets cheaper by itself | No, but slower HDD storage is available | Yes | With the storage class Intelligent-Tiering | With the storage class Intelligent-Tiering |
| Snapshots for users | Shadow copies | Yes | Yes | No |
| Active Directory | **Required** | Only for SMB | No | No |

For a simple Linux share, first look at [EFS](../efs/index.md).

## Daily check

```bash
aws fsx describe-file-systems \
  --query 'FileSystems[].[FileSystemId,FileSystemType,Lifecycle,StorageCapacity,FailureDetails.Message]' --output table

aws fsx describe-backups --query 'sort_by(Backups,&CreationTime)[-10:].[CreationTime,Lifecycle,Type,FileSystem.FileSystemId]' --output table
```

`Lifecycle` should be `AVAILABLE`. Set alarms in CloudWatch for free storage (`FreeStorageCapacity`, or `StorageCapacityUtilization` for ONTAP) and for the use of the throughput.

## Network

| Type | Ports |
|---|---|
| Windows | TCP 445, and TCP 5985 for administration with PowerShell. Also all ports of [Active Directory](../../../../compute/windows-server/active-directory/index.md) to the domain controllers |
| ONTAP | 445, 2049, 111, 635, 3260 for iSCSI, 443 and 22 for administration |
| OpenZFS | 2049, 111, 20001-20003 |
| Lustre | 988, 1018-1023 |

## More storage or speed

```bash
aws fsx update-file-system --file-system-id <file-system-id> --storage-capacity 2048
aws fsx describe-file-systems --file-system-ids <file-system-id> --query 'FileSystems[].AdministrativeActions[].[AdministrativeActionType,Status,ProgressPercent]'
```

- For Windows, the increase must be at least 10 %, and there are six hours between two changes. The storage **can't be made smaller**.
- A change of the throughput switches to the other server for a short time. With Single-AZ, the share is interrupted.
- With ONTAP, also look at the size of the volume, not only the file system.

## State "Misconfigured" (Windows)

The file system can't work with Active Directory any more. It may still run, but can fail at any time, and backups may not work.

| Cause | Solution |
|---|---|
| Password of the service account has expired or was changed | Enter the new one, see below |
| Domain controllers can't be reached | Security groups, routes and DNS addresses |
| Service account lost its rights in the OU | Delegate them again |
| Somebody moved or deleted the computer object | Contact AWS Support. Never move these objects |

```bash
aws fsx update-file-system --file-system-id <file-system-id> \
  --windows-configuration 'SelfManagedActiveDirectoryConfiguration={UserName=<user>,Password=<password>}'
```

A password in a command ends up in the history of the shell. The console is better here.

## Tips

- Use the DNS name, never the IP address. For Windows with Multi-AZ, clients otherwise lose the connection after a switch.
- Choose the weekly maintenance window yourself. Single-AZ is interrupted during this time.
- Automatic backups are **deleted together with the file system**. Backups that you made yourself, or those in AWS Backup, stay.
- For ONTAP, use the [NetApp commands](../../../../storage/index.md) that you know, with the user `fsxadmin`.

## Sources

- [Which FSx should I choose?](https://aws.amazon.com/fsx/when-to-choose-fsx/)
- [Misconfigured state](https://repost.aws/knowledge-center/fsx-windows-misconfigured-state)
- [FSx for Windows: storage capacity](https://docs.aws.amazon.com/fsx/latest/WindowsGuide/managing-storage-capacity.html)

## See also

- [EFS](../efs/index.md)
- [SMB](../../../../networking/protocols/smb/index.md)
