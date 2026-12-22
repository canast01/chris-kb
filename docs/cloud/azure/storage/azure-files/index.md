---
tags:
  - azure
  - storage
description: "Azure Files: SSD or HDD, sign in without the account key, connect Windows and Linux, snapshots and restore, port 445, and mount errors 13, 112 and 115."
---
# Azure Files

<div class="kb-summary">
Azure Files is a shared folder without a file server. Windows and Linux connect with SMB, Linux also with NFS.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

w: "Windows"
l: "Linux"
e: "Active Directory\nor Entra ID"
s: "File share"

w -> e: "sign in"
w -> s: "SMB, port 445"
l -> s: "SMB 445 or\nNFS 2049"
```

## Limits

For shares with the "provisioned v2" price model. You choose size, IOPS and throughput separately.

| | SSD | HDD |
|---|---|---|
| Size | 32 GiB–256 TiB | 32 GiB–256 TiB |
| IOPS | Up to 102,400 | Up to 50,000 |
| Throughput | Up to 10,340 MiB/s | Up to 5,120 MiB/s |
| Largest file | 4 TiB | 4 TiB |
| NFS | Yes | No |

A single file reaches much less. One server with one thread also won't reach these numbers.

## Sign in without the account key

Microsoft recommends signing in with an identity. The account key gives everybody full rights to all files, and you don't see who changed what.

| Your situation | Method |
|---|---|
| Servers in Active Directory | Active Directory Domain Services |
| Devices in Entra ID | Entra Kerberos |
| Domain in Entra Domain Services | Entra Domain Services |

You need rights in **two places**: a role for the share, for example "Storage File Data SMB Share Contributor", and the usual Windows rights (NTFS) for folders. The stricter one wins.

## Windows

```powershell
Test-NetConnection -ComputerName <account>.file.core.windows.net -Port 445
New-PSDrive -Name Z -PSProvider FileSystem -Root "\\<account>.file.core.windows.net\<share>" -Persist
klist get cifs/<account>.file.core.windows.net
```

With identities, you need no password here. `klist` shows whether Windows got a ticket.

Many internet providers and companies block port 445. Use a VPN, ExpressRoute and a [private endpoint](../private-endpoints/index.md), not an open port.

## Linux with SMB

If you must use the key, put it into a file that only root can read. **Never** write it into `/etc/fstab` or on the command line: every user can see both.

```bash
sudo install -d -m 700 /etc/smbcredentials
sudo install -m 600 /dev/null /etc/smbcredentials/<account>.cred
sudoedit /etc/smbcredentials/<account>.cred      # username=<account>  and  password=<key>
```

```text title="/etc/fstab"
//<account>.file.core.windows.net/<share> /mnt/share cifs _netdev,nofail,credentials=/etc/smbcredentials/<account>.cred,serverino,nosharesock,actimeo=30,mfsymlinks,dir_mode=0750,file_mode=0640,uid=<user>,gid=<group> 0 0
```

```bash
sudo mkdir -p /mnt/share
sudo findmnt --verify
sudo mount /mnt/share
df -h /mnt/share
```

`nofail` lets the server start even if the share is missing.

## Linux with NFS

- Only with SSD, and only from your network: private endpoint or service endpoint.
- NFS 4.1. There's no sign-in: whoever reaches the share from the allowed network gets in.
- Root squash decides what `root` may do on the share.
- To encrypt the traffic, use the AZNFS mount helper. See the guide under Sources.

## Snapshots and restore

- Take up to 200 snapshots for each share. Azure Backup does it on a schedule. Do that instead of a script.
- Windows users restore files themselves: right-click → **Restore previous versions**.
- **Soft delete** protects a whole deleted share, not single files. Set at least 14 days.
- Snapshots are in the same account. Against ransomware you also need a [backup in a vault](../../backup-dr/index.md).

```bash
az storage account file-service-properties update --resource-group <rg> --account-name <account> \
  --enable-delete-retention true --delete-retention-days 14
az storage share-rm list --resource-group <rg> --storage-account <account> \
  --query "[].{name:name, quotaGiB:shareQuota, protocol:enabledProtocols}" --output table
```

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Windows error 53, 67 | Port 445 is blocked, or wrong name | `Test-NetConnection`, `nslookup` |
| Windows error 5 | Rights, or keys are turned off | Check role and NTFS |
| Windows error 1326 | Wrong key or old saved password | `cmdkey /list` |
| Linux `mount error(13)` | Encryption, firewall, keys turned off | Try SMB 3.1.1. Check the network rules |
| Linux `mount error(115)` | Port 445, or client without SMB 3 encryption | `nc -zv <account>.file.core.windows.net 445` |
| Linux `mount error(112)` "Host is down" | Connection was idle, network problem | Newer kernel. Mount again |
| File can't be deleted | Somebody has it open | `az storage share list-handle` |
| Slow with many small files | Every file needs several requests | SSD, more threads, pack files together |

Microsoft has a test program for Windows and Linux: [AzFileDiagnostics](https://learn.microsoft.com/troubleshoot/azure/azure-storage/files/connectivity/files-troubleshoot-smb-connectivity).

## Sources

- [Plan Azure Files](https://learn.microsoft.com/azure/storage/files/storage-files-planning)
- [Limits](https://learn.microsoft.com/azure/storage/files/storage-files-scale-targets)
- [Sign in with identities](https://learn.microsoft.com/azure/storage/files/storage-files-active-directory-overview)
- [Linux with SMB](https://learn.microsoft.com/azure/storage/files/storage-how-to-use-files-linux)
- [Linux with NFS](https://learn.microsoft.com/azure/storage/files/storage-files-how-to-mount-nfs-shares)

## See also

- [Storage Accounts](../storage-accounts/index.md)
- [Private Endpoints](../private-endpoints/index.md)
