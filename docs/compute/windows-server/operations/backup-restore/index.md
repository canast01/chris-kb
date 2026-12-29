---
tags:
  - windows
  - operations
description: "Back up Windows Server with Windows Server Backup, restore files, the system state or the whole server, and test that the backups work."
---
# Windows Server — Backup and Restore

<div class="kb-summary">
Back up a server, restore files or the whole machine, and prove that the backup works.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
q: "What do you need back?" {shape: diamond}
a: "Restore files"
b: "Restore the system state"
c: "Restore the whole server"
q -> a: "Files or folders"
q -> b: "Registry or roles"
q -> c: "It won't start"
```

!!! note "What was checked"
    The facts come from [Microsoft's Windows Server documentation](https://learn.microsoft.com/en-us/windows-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** Backup Operators or local Administrators, in an administrator command prompt. Only Administrators can set a schedule
- **Changes:** a restore replaces newer data. Restore to a different folder first when you can
- **Names:** replace anything in `<angle brackets>` with your own value

This page uses **Windows Server Backup**, which is built in. If you use another backup product, follow its own guide. Don't run both on the same data without checking that they work together.

For a domain controller, use [Active Directory — Backup & Restore](../../active-directory/operations/backup-restore.md).

## Install the Feature

```powershell
Install-WindowsFeature Windows-Server-Backup -IncludeManagementTools
```

## Back Up Now

This backs up everything needed to rebuild the server (a bare-metal backup), plus one data drive:

```cmd
wbadmin start backup -allCritical -include:<data-drive>: -backupTarget:<backup-drive>:
wbadmin get versions -backupTarget:<backup-drive>:
```

The backup drive can't be one of the drives you are backing up.

!!! warning "A shared folder keeps only one backup"
    A new backup to the same shared folder overwrites the last one. If it fails halfway, you may have no backup at all. Use a different subfolder for each backup.

## Back Up Every Day

```cmd
wbadmin enable backup -addtarget:<backup-drive>: -schedule:02:00 -allCritical -include:<data-drive>:
wbadmin enable backup
```

The second command shows the schedule.

!!! danger "Give a drive letter, not a disk identifier"
    If you give a whole disk as the target, Windows **formats it** and erases everything on it.

## Check the Last Backup

```powershell
Get-WBSummary | Select-Object LastSuccessfulBackupTime, LastBackupResultHR, NumberOfVersions
```

`LastBackupResultHR` should be `0`, and the time should match your schedule.

## Restore Files

1. Find the backup. Note its version, which looks like `12/29/2026-02:00`:

    ```cmd
    wbadmin get versions -backupTarget:<backup-drive>:
    ```

2. Restore the folder to a **new** place:

    ```cmd
    wbadmin start recovery -version:<version> -itemType:File -items:<drive>:\<folder> -recursive -recoveryTarget:<drive>:\Restored
    ```

3. Check the files, then copy back only what you need.

## Restore the System State

The system state holds the registry, boot files and the settings of some roles. The server must restart at the end.

```cmd
wbadmin start systemstaterecovery -version:<version> -backupTarget:<backup-drive>:
```

## Restore the Whole Server

1. Start the server from the Windows Server installation media, and choose the repair option instead of installing.
2. Open the command prompt. This command only works there, in the Windows Recovery Environment.
3. Find the backup and restore it:

    ```cmd
    wbadmin get versions -backupTarget:<backup-location>
    wbadmin start sysrecovery -version:<version> -backupTarget:<backup-location>
    ```

4. Restart, then follow [Verify](#verify).

If the drive uses BitLocker, have the recovery password ready.

## Verify

A backup you have never restored is only a hope. On a schedule you agree with the business:

1. Restore a few files to a new folder.
2. Compare one with the original. The two hashes should match if the file hasn't changed since the backup:

    ```powershell
    Get-FileHash <original-file>, <restored-file> | Format-List Path, Hash
    ```

3. Once in a while, restore a whole server on a separate network.

## See also

- [Windows Server — Health checks](../health-checks/index.md)
- [Windows Server — Encryption](../../security/encryption/index.md)
- [wbadmin (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wbadmin)
