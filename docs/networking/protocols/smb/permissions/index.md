---
tags:
  - networking
description: "SMB share permissions explained: how they work together with NTFS rights, a simple group model, and how to view and change them."
---
# SMB Share Permissions

<div class="kb-summary">
Over the network, Windows checks two lists: the share and the folder (NTFS). A user can only do what **both** allow. On the server itself, only NTFS counts.

*Applies to: Windows Server 2019 to 2025*
</div>

```d2
direction: right

u: "User over\nthe network"
s: "Share rights\nallow it?" {shape: diamond}
n: "NTFS rights\nallow it?" {shape: diamond}
ok: "Access"
no: "Access is denied"

u -> s
s -> n: "Yes"
s -> no: "No"
n -> ok: "Yes"
n -> no: "No"
```

## How the result comes about

1. **In each list**, all groups of the user are added up. Read from one group and Change from another make Change.
2. A **Deny** entry wins over an Allow in the same list.
3. **Between the two lists**, the smaller result counts.

| Share | NTFS | Result over the network |
|---|---|---|
| Full Control | Read | Read |
| Read | Modify | Read |
| Change | Modify | Modify |
| Change | Full Control | Modify. The user can't change rights |
| No entry | Full Control | No access |

## Levels

| Level | Allows |
|---|---|
| Read | View and open |
| Change | Also create, change and delete |
| Full | Also change rights, if NTFS allows it too |

## Recommendation

Control access with NTFS, and keep the share simple:

- **Share:** `Authenticated Users` with **Change**, or the groups of this share. Administrators get Full.
- **NTFS:** the exact rights, only for groups.
- Not `Everyone` with Full Control. Then users with NTFS Full Control over their own files can change rights over the network.
- Avoid Deny. It's hard to find later.

### Groups

| Group | Contains | Example |
|---|---|---|
| Role | People | `Finance-Staff` |
| Access | Role groups | `FS_Finance_RW` |

The rights only name access groups. When somebody changes jobs, you only change the role group.

!!! note "A new group works after the next sign-in"
    A user's groups are written into the ticket at sign-in. After a change, the user has to sign out and in again.

## View and change

```powershell
Get-SmbShareAccess -Name Finance

Grant-SmbShareAccess  -Name Finance -AccountName "CORP\FS_Finance_RW" -AccessRight Change
Revoke-SmbShareAccess -Name Finance -AccountName "Everyone"
Get-SmbShareAccess -Name Finance
```

`Revoke` removes Allow entries. A Deny entry is removed with `Unblock-SmbShareAccess`.

## Find shares that are too open

```powershell
Get-SmbShare -Special $false | ForEach-Object { Get-SmbShareAccess -Name $_.Name } |
  Where-Object { $_.AccountName -match 'Everyone|Domain Users|Authenticated Users' } |
  Select-Object Name, AccountName, AccessRight
```

A hit isn't an error by itself. Check the NTFS rights of that folder next.

## Record access

Event 5140 (share opened) and 5145 (each file check) are only written if the audit policy is on. 5145 creates huge logs on a file server, so only turn it on for a short time:

```powershell
auditpol /get /subcategory:"File Share","Detailed File Share"
auditpol /set /subcategory:"File Share" /success:enable /failure:enable
```

## Sources

- [Microsoft: Grant-SmbShareAccess](https://learn.microsoft.com/en-us/powershell/module/smbshare/grant-smbshareaccess)
- [Microsoft: Event 5145](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-5145)

## See also

- [NTFS permissions](../ntfs/index.md)
- [Shares](../shares/index.md)
