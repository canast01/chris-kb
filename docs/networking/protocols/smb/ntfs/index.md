---
tags:
  - networking
description: "NTFS permissions explained: levels, inheritance, icacls with backup and restore, effective access, ownership and auditing."
---
# NTFS Permissions

<div class="kb-summary">
NTFS rights protect files on the server and over the network. Save the current rights before every larger change, because there's no undo.

*Applies to: Windows Server 2019 to 2025*
</div>

```d2
direction: down

r: "Shares\nAdministrators: Full"
f: "Finance\n+ Finance group: Modify"
i: "Invoices\ninherits both"
c: "Confidential\ninheritance is off:\nonly the managers group"

r -> f: "inherits"
f -> i: "inherits"
f -> c: "stopped"
```

## Levels

| Level | icacls | Allows |
|---|---|---|
| Read & Execute | `RX` | View folders, open files, start programs |
| Read | `R` | Open files |
| Write | `W` | Create and change, but not delete |
| Modify | `M` | Read, write and delete. Right for most users |
| Full Control | `F` | Also change rights and the owner |

Users normally need **Modify**, not Full Control. With Full Control, they can lock out the administrators.

## View

```powershell
icacls D:\Shares\Finance
(Get-Acl D:\Shares\Finance).Access | Format-Table IdentityReference, FileSystemRights, AccessControlType, IsInherited
```

| Mark in icacls | Meaning |
|---|---|
| `(I)` | Inherited from above |
| `(OI)(CI)` | Goes down to files and folders |
| `(IO)` | Only for things below, not for this folder |
| `(DENY)` | Denied |

## Save, change, restore

```powershell
# 1. Save the rights of the folder and everything below
icacls D:\Shares\Finance /save D:\acl-backup\finance.txt /T /C

# 2. Change
icacls D:\Shares\Finance /grant "CORP\FS_Finance_RW:(OI)(CI)M"
icacls D:\Shares\Finance /remove:g "CORP\OldGroup"

# 3. If something went wrong: restore into the PARENT folder
icacls D:\Shares /restore D:\acl-backup\finance.txt
```

The saved file has paths that start with `Finance\`. That's why `/restore` gets the folder **above**.

!!! danger "Commands that change everything below"
    - `icacls <folder> /reset /T` removes all special rights below and leaves only the inherited ones. Protected subfolders become visible to everyone who may see the parent.
    - The check box "Replace all child object permission entries" in Explorer does the same.

    Save first, and never run them on a whole drive.

## Inheritance

```powershell
# Stop inheritance, but keep the present rights as own entries
icacls D:\Shares\Finance\Confidential /inheritance:d

# Then remove those that shouldn't be there
icacls D:\Shares\Finance\Confidential /remove:g "CORP\FS_Finance_RW"

# Turn it on again
icacls D:\Shares\Finance\Confidential /inheritance:e
```

Interrupt inheritance as rarely as possible, and near the top. Better make a separate share than rights that change five levels down.

## Moved files keep their old rights

- **Copy**, or move to another drive: the file gets the rights of the new folder.
- **Move on the same drive:** it keeps its own entries, and the inherited ones are often only updated at the next change of rights.

So after moving something within a drive, look at its rights.

## What can this user really do?

In Explorer: **Properties > Security > Advanced > Effective Access > Select a user**. This includes groups. To include the share, select the share in **Computer Management** or run it on the server through the network path.

Entries in `Get-Acl` with the name of a user aren't enough, because most rights come through groups.

## Owner

The owner can always change the rights. Set it to the administrators for shared folders:

```powershell
icacls D:\Shares\Finance /setowner "BUILTIN\Administrators" /T /C
```

`takeown` is for folders that you can't open as an administrator any more. Afterwards, grant rights again, and write down that you did it.

## Record access

Two things are necessary: the audit policy, and an entry on the folder.

```powershell
auditpol /set /subcategory:"File System" /success:enable /failure:enable

$acl  = Get-Acl D:\Shares\Finance -Audit
$rule = [System.Security.AccessControl.FileSystemAuditRule]::new("Everyone", "Delete,DeleteSubdirectoriesAndFiles", "ContainerInherit,ObjectInherit", "None", "Success")
$acl.AddAuditRule($rule)
Set-Acl D:\Shares\Finance $acl
```

Deleted files then appear as events 4663 and 4660 in the Security log. Only record what you'll look at. Recording every read fills the log within hours.

## Sources

- [Microsoft: icacls](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/icacls)
- [Microsoft: Permissions when copying and moving files](https://learn.microsoft.com/en-us/troubleshoot/windows-client/windows-security/permissions-on-copying-moving-files)

## See also

- [Share permissions](../permissions/index.md)
- [Shares](../shares/index.md)
