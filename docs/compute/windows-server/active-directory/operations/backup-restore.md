---
tags:
  - windows
  - operations
description: "Back up Active Directory domain controllers, bring back deleted users, restore a domain controller, and know when to use the forest recovery guide."
---
# Active Directory — Backup & Restore

<div class="kb-summary">
Back up domain controllers, bring back deleted users, and choose the right kind of restore.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
q: "What went wrong?" {shape: diamond}
r: "Is the Recycle Bin on?" {shape: diamond}
o: "Is another DC still healthy?" {shape: diamond}
a: "Restore from the Recycle Bin"
b: "Authoritative restore"
c: "Build a new DC"
d: "Follow the forest recovery guide"
q -> r: "Deleted objects"
q -> o: "A DC failed"
r -> a: "Yes"
r -> b: "No"
o -> c: "Yes"
o -> d: "No"
```

DC means domain controller.

!!! note "What was checked"
    The facts come from [Microsoft's Active Directory documentation](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview). Nothing here was run on a production domain.

## Before you begin

- **Access:** Domain Admin, and the DSRM password for a restore
- **Changes:** a restore can undo newer changes. Practice it on a separate network first
- **Names:** replace anything in `<angle brackets>` with your own value

## What to Back Up

- Back up the **system state** of at least **two DCs in every domain**, every day
- Keep a copy that AD accounts can't delete. An attacker who controls AD can otherwise remove your backups too
- A backup is only useful until the **tombstone lifetime** ends, usually 180 days. Don't restore an older one
- Protect the backups like a DC. They hold every password hash

!!! warning "A VM snapshot isn't a backup"
    Microsoft says not to restore a DC from a snapshot. Use a backup tool that supports Active Directory.

## Back Up a DC

Install the feature once:

```powershell
Install-WindowsFeature Windows-Server-Backup -IncludeManagementTools
```

Then, in an administrator command prompt:

```cmd
wbadmin start systemstatebackup -backupTarget:<drive>:
wbadmin get versions -backupTarget:<drive>:
```

You can also use a shared folder, such as `\\<server>\<share>`. Each new backup there replaces the last one, so use a new folder each time.

See when every DC's partitions were last backed up:

```cmd
repadmin /showbackup *
```

## Turn On the Recycle Bin

Do this **before** you need it. It only helps with objects deleted afterwards, and you can't turn it off again.

```powershell
Get-ADOptionalFeature -Filter 'Name -like "Recycle Bin*"' | Select-Object Name, EnabledScopes
Enable-ADOptionalFeature -Identity 'Recycle Bin Feature' `
  -Scope ForestOrConfigurationSet -Target (Get-ADForest).Name
```

If `EnabledScopes` isn't empty, it's already on.

## Bring Back a Deleted Object

1. Find it, and check that it's the right one:

    ```powershell
    Get-ADObject -Filter 'isDeleted -eq $true -and Name -like "*<name>*"' `
      -IncludeDeletedObjects -Properties lastKnownParent, whenChanged |
      Select-Object Name, ObjectClass, ObjectGUID, lastKnownParent, whenChanged
    ```

2. Restore only that one:

    ```powershell
    Restore-ADObject -Identity <ObjectGUID>
    ```

3. Check the user's groups, and test the login

**Never pipe a search into `Restore-ADObject`.** It restores everything that matches.

If a whole OU was deleted, restore the OU first, then the objects that were in it. If the old OU is gone, add `-TargetPath` with a new one.

## Restore a Failed DC

If another DC in the domain is healthy, **don't restore. Build a new one:**

1. [Move the roles](procedures.md#move-the-fsmo-roles) if the failed DC held any
2. [Remove the failed DC](procedures.md#remove-a-dc-that-is-gone) from AD
3. [Add a new DC](procedures.md#add-a-dc)

If you must restore, do a **non-authoritative** restore. The DC then gets newer changes from the others:

1. Start in Directory Services Restore Mode (DSRM):

    ```cmd
    bcdedit /set safeboot dsrepair
    shutdown /r /t 0
    ```

2. Log in as `.\Administrator` with the DSRM password
3. Restore the newest good backup:

    ```cmd
    wbadmin get versions -backupTarget:<location>
    wbadmin start systemstaterecovery -version:<version> -backupTarget:<location>
    ```

4. Go back to a normal start:

    ```cmd
    bcdedit /deletevalue safeboot
    shutdown /r /t 0
    ```

Don't add `-authsysvol` here. It would push old Group Policy files to every DC.

## Restore Deleted Objects without the Recycle Bin

This is an **authoritative** restore. It marks old objects as newer than the deletion.

1. Do steps 1 to 3 above on one DC, but **don't restart yet**
2. Mark the smallest part you need:

    ```cmd
    ntdsutil "activate instance ntds" "authoritative restore" "restore object \"<object_DN>\"" q q
    ```

    For a whole OU, use `restore subtree` instead. It also puts back old passwords and settings for everything in it

3. Keep the two files it creates. The `.ldf` file is for group memberships
4. **Disconnect the network.** Then restart normally, as in step 4 above
5. Stop the DC from receiving the deletion:

    ```cmd
    repadmin /options <dc> +DISABLE_INBOUND_REPL
    ```

6. Connect the network, and send the objects out:

    ```cmd
    repadmin /syncall /d /e /P <dc> <domain_DN>
    ```

7. If group memberships are missing, run `ldifde -i -f <file>.ldf`
8. Turn replication back on:

    ```cmd
    repadmin /options <dc> -DISABLE_INBOUND_REPL
    ```

Read [Microsoft's full steps](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/retore-deleted-accounts-and-groups-in-ad) first, above all if groups were deleted too.

## If Every DC Is Lost or Attacked

Get help from Microsoft and your security team. Then follow the [forest recovery guide](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/forest-recovery-guide/ad-forest-recovery-guide). Print it now, because you may not be able to open it that day.

## Verify

```cmd
repadmin /replsummary
dcdiag /test:sysvolcheck /test:advertising
```

- There are no failures, and `\\<domain>\SYSVOL` opens
- The restored people can log in, and they have their groups
- Someone tested a restore this year

## See also

- [Active Directory — Procedures](procedures.md)
- [Active Directory — Health checks](health-checks.md)
- [Use the Recycle Bin (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/adac/active-directory-recycle-bin)
