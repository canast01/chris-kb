---
tags:
  - netapp
  - operations
description: "How to restore with SnapCenter safely, and how to back up its own repository."
---
# SnapCenter — Backup & Restore

<div class="kb-summary">
How to restore with SnapCenter safely, and how to back up its own repository.

*Applies to: NetApp SnapCenter 6.2*
</div>
![SnapCenter — Backup & Restore](../../../../../assets/storage-netapp-snapcenter-operations-backup-restore.svg)

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

---

## Before every restore

1. Find out what will be overwritten. Save any newer data you need.
2. Ask the application owner to confirm the backup, the recovery point and the location.
3. If you can, restore to a different location first, and check the data there.
4. For SnapMirror active sync with the SQL Server or Windows plug-in, use the backup on
   the **primary** storage.

## SQL Server Database Restore

- Stop users **and SQL Server Agent jobs** from using the database first. The restore
  can't run while they're using it.
- You can restore to a different location so that you don't replace production. This
  doesn't work for **system databases**.
- To restore up to the latest transaction, you need an **unbroken set of transaction
  logs**. SnapCenter backs up the last active log before it restores the database.
- A point-in-time restore starts a **new recovery path**. Take a new **full backup**
  straight afterwards, and don't use its logs with the old full backup.
- SnapCenter doesn't use volume-based SnapRestore for SQL Server.

Guides: [restore types](https://docs.netapp.com/us-en/snapcenter/protect-scsql/reference_types_of_restore_operations.html),
[restore steps](https://docs.netapp.com/us-en/snapcenter/protect-scsql/task_restore_sql_server_database_backups.html) and
[restore from secondary storage](https://docs.netapp.com/us-en/snapcenter/protect-scsql/task_restore_a_sql_server_database_from_secondary_storage.html)

## Oracle Database Restore

- Check that you have all the archive logs you need. If they aren't in the usual place,
  mount the snapshot that has them and enter that path as external archive logs.
- **All Datafiles** doesn't restore control files, archive logs or redo logs.
- SnapCenter **doesn't restore the SPFILE or password file**, so back them up separately.

Guides: [restore steps](https://docs.netapp.com/us-en/snapcenter/protect-sco/task_restore_an_oracle_database.html) and
[mount a backup](https://docs.netapp.com/us-en/snapcenter/protect-sco/task_mount_and_unmount_databases_backups.html). Unmount
any backup you mounted yourself when you finish.

## Windows File System Restore

!!! danger "This overwrites the original location"
    You can't restore to another location, or restore a system or boot volume. To recover
    **one file**, clone the backup and copy the file from the clone.

Before you restore, stop any backup or other scheduled job that's using the file system.
If it contains a database, **you must restore the database too**. Follow
[NetApp's steps](https://docs.netapp.com/us-en/snapcenter/protect-scw/task_restore_windows_file_system_backups.html).

## Other plug-ins

Use NetApp's guide for your plug-in and version. Don't use the SQL Server, Oracle or Windows
steps for another application.

---

## Protect the SnapCenter repository

The repository stores SnapCenter's jobs, policies and settings. **Don't stop MySQL and copy
its files by hand.** The old steps used a service name that may be wrong, and they copied
the files even if the service didn't stop.

Use [`Protect-SmRepository`](https://docs.netapp.com/us-en/snapcenter-cmdlets/Protect-SmRepository.html). It sets up scheduled backups. The path must be on a
**NetApp disk** on the repository host, and the reference says **virtual disks aren't
supported**. Choose a schedule that meets your recovery needs:

```powershell
# Enter your sign-in details when asked. Don't type a password in the command.
Open-SmConnection -SMSbaseUrl https://snapcenter.example.com:8146
Protect-SmRepository -HostName sc01.example.com -Path E:\DATA -Schedule @{"ScheduleType"="hourly";"StartTime"="12/1/2026 1:00 AM"} -RetentionCount 24

# Check that a scheduled backup was made
Get-SmRepositoryBackups
```

`-RetentionCount 24` is only an example. While you restore the repository, its database
isn't available, which affects other SnapCenter jobs. Follow [NetApp's repository guide](https://docs.netapp.com/us-en/snapcenter/admin/concept_manage_the_snapcenter_server_repository.html).

### Back up the whole server

This starts a job. **Wait for it to finish, and check that it worked:**

```powershell
# Enter your sign-in details when asked. Don't type a password in the command.
Open-SmConnection -SMSbaseUrl https://snapcenter.example.com:8146
New-SmServerBackup -TargetPath E:\Data
```

Keep a copy somewhere safe that doesn't depend on this server. The recovery server needs the
same installation folder and port. Audit settings **aren't included**, so set them up again
after you recover. See [`New-SmServerBackup`](https://docs.netapp.com/us-en/snapcenter-cmdlets/New-SmServerBackup.html) and
[NetApp's recovery guide](https://docs.netapp.com/us-en/snapcenter/get-started/concept_disaster_recovery.html).

---

## Verify

- The application owner has checked the restored data
- Users and scheduled jobs are running again, and a new backup has succeeded
- After a SQL Server point-in-time restore, the new **full** backup has succeeded

---

## See also

- [Snapcenter — Procedures](../procedures/)
- [Snapcenter — Health Checks](../health-checks/)
- [Snapcenter — Common Issues](../../troubleshooting/common-issues/)
