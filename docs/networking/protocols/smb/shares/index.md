---
tags:
  - networking
description: "Create and manage SMB shares on Windows Server: a safe new share, hidden shares, access-based view, encryption, offline files and DFS paths."
---
# SMB Shares

<div class="kb-summary">
Set the NTFS rights on the folder first, and create the share after that. Then nobody sees data for a moment that they shouldn't.

*Applies to: Windows Server 2019 to 2025*
</div>

```d2
direction: right

g: "1. Groups"
f: "2. Folder with\nNTFS rights"
s: "3. Share"
t: "4. Test as a\nnormal user"
d: "5. DFS path\nfor users"

g -> f -> s -> t -> d
```

## New share

```powershell
# Folder and rights. Users get rights only through groups
New-Item -ItemType Directory D:\Shares\Finance
icacls D:\Shares\Finance /inheritance:r
icacls D:\Shares\Finance /grant "SYSTEM:(OI)(CI)F" "BUILTIN\Administrators:(OI)(CI)F"
icacls D:\Shares\Finance /grant "CORP\FS_Finance_RW:(OI)(CI)M" "CORP\FS_Finance_RO:(OI)(CI)RX"

# Share
New-SmbShare -Name Finance -Path D:\Shares\Finance `
  -FullAccess "CORP\FS_Admins" `
  -ChangeAccess "CORP\FS_Finance_RW" `
  -ReadAccess "CORP\FS_Finance_RO" `
  -FolderEnumerationMode AccessBased -CachingMode None -EncryptData $true
```

`/inheritance:r` removes all inherited rights, so give the new ones in the same session. Do this on a **new, empty** folder. For an existing one, see [NTFS](../ntfs/index.md#inheritance).

## Useful settings

| Setting | Effect |
|---|---|
| `FolderEnumerationMode AccessBased` | Users only see folders that they may open |
| `EncryptData $true` | Encrypted on the network. Clients without version 3 can't connect |
| `CachingMode None` | No offline copies on laptops |
| `ConcurrentUserLimit` | Upper limit of users at the same time. 0 is no limit |

```powershell
Set-SmbShare -Name Finance -FolderEnumerationMode AccessBased
Get-SmbShare -Name Finance | Format-List *
```

## Hidden and administrative shares

- A name with `$` at the end isn't **shown**, but everyone who knows it can try to open it. It isn't protection.
- `C$`, `ADMIN$` and `IPC$` belong to Windows. Backup, deployment and clusters need them, so leave them alone.

## A path that doesn't change: DFS

With a DFS namespace, users open `\\corp.example.com\Files\Finance`. When the data moves to another server, you change the target, and the path stays the same.

```powershell
Install-WindowsFeature FS-DFS-Namespace, RSAT-DFS-Mgmt-Con
New-DfsnRoot -Path "\\corp.example.com\Files" -TargetPath "\\fs01\Files" -Type DomainV2
New-DfsnFolder -Path "\\corp.example.com\Files\Finance" -TargetPath "\\fs01.corp.example.com\Finance"
```

!!! warning "A second target doesn't copy anything"
    DFS namespaces only point to shares. If you add a second server, you have to copy the data yourself, for example with DFS Replication. Without that, users see different files, depending on the server. And with replication, two people who change the same file at the same time lose one of the changes.

## Remove a share

```powershell
# Is somebody still using it?
Get-SmbOpenFile | Where-Object Path -like "D:\Shares\Finance*" | Select-Object ClientUserName, Path
Remove-SmbShare -Name Finance
```

This only removes the share. The files stay.

## List all shares

```powershell
Get-SmbShare -Special $false | ForEach-Object {
  Get-SmbShareAccess -Name $_.Name
} | Export-Csv .\share-rights.csv -NoTypeInformation
```

## Sources

- [Microsoft: New-SmbShare](https://learn.microsoft.com/en-us/powershell/module/smbshare/new-smbshare)
- [Microsoft: DFS Namespaces](https://learn.microsoft.com/en-us/windows-server/storage/dfs-namespaces/dfs-overview)

## See also

- [Share permissions](../permissions/index.md)
- [NTFS permissions](../ntfs/index.md)
