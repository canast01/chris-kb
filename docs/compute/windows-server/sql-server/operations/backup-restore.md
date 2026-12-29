---
tags:
  - windows
  - operations
description: "Back up SQL Server with full, differential and log backups, test a restore, and recover a database to a point in time."
---
# SQL Server — Backup Restore

<div class="kb-summary">
Back up SQL Server databases, prove the backups work, and go back to just before a mistake.

*Applies to: SQL Server 2019, 2022 and 2025 on Windows Server*
</div>

```d2
direction: down
a: "Full backup"
b: "Differential backup, if you use one"
c: "Every log backup, in order"
d: "Bring the database online"
q: "Is the data right?" {shape: diamond}
e: "Write down the date and time taken"
f: "Fix the backup now"
a -> b
b -> c
c -> d
d -> q
q -> e: "Yes"
q -> f: "No"
```

!!! note "What was checked"
    The facts come from [Microsoft's SQL Server documentation](https://learn.microsoft.com/en-us/sql/sql-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** `db_backupoperator` for backups, and `sysadmin` or `dbcreator` for restores
- **Changes:** backups add load. **A restore can replace data**, so test on a separate server
- **Names:** replace anything in `<angle brackets>` with your own value

## Know the Recovery Model

| Model | Log backups | You can go back to |
|---|---|---|
| Full | **Needed**, or the log keeps growing | Almost any moment |
| Bulk-logged | Needed | The end of a backup, if there were bulk changes |
| Simple | Not possible | The last full or differential backup |

Changing from full to simple breaks the chain of log backups. After you change back, take a full or differential backup at once.

## Take a Backup

```sql
BACKUP DATABASE [<database>] TO DISK = N'<folder>\<database>_full.bak'
  WITH CHECKSUM, COMPRESSION, STATS = 10;
BACKUP DATABASE [<database>] TO DISK = N'<folder>\<database>_diff.bak'
  WITH DIFFERENTIAL, CHECKSUM, COMPRESSION, STATS = 10;
BACKUP LOG [<database>] TO DISK = N'<folder>\<database>_log.trn'
  WITH CHECKSUM, COMPRESSION;
```

- Use a new file name each time. Otherwise SQL Server adds the new backup to the same file
- For an extra backup outside the schedule, add `COPY_ONLY`
- **If another tool already takes log backups, don't take your own.** Each tool then has only part of the chain
- Back up `master` and `msdb` too. They hold logins and jobs
- If the database uses TDE, or the backup is encrypted, [back up the certificate](../security/encryption.md#encrypt-a-database-with-tde). Without it, you can't restore

Copy the backups to another place that the SQL Server can't delete from.

## Check a Backup File

```sql
RESTORE VERIFYONLY FROM DISK = N'<file>' WITH CHECKSUM;
```

This shows that the file can be read. **It doesn't prove that the database is good.** Only a test restore does.

## Test a Restore

Use a separate test server, the same version or newer. Keep it away from the live apps.

1. See which files are in the backup:

    ```sql
    RESTORE FILELISTONLY FROM DISK = N'<file>';
    ```

2. Restore under a **new name**, with new file paths:

    ```sql
    RESTORE DATABASE [<test_name>] FROM DISK = N'<file>'
      WITH MOVE N'<data_name>' TO N'<folder>\<test_name>.mdf',
           MOVE N'<log_name>' TO N'<folder>\<test_name>.ldf',
           CHECKSUM, STATS = 10;
    ```

3. Check the restored database:

    ```sql
    DBCC CHECKDB (N'<test_name>') WITH NO_INFOMSGS;
    ```

4. Compare row counts and the newest records with what you expect
5. Write down the date and how long it took. That's your real recovery time

**Don't add `REPLACE`.** It lets a restore overwrite a different database.

## Go Back to a Point in Time

This works with the full recovery model. Restore under a new name, and leave the damaged database alone.

1. Take a log backup of the damaged database, so you have its latest changes. If a backup tool takes the log backups, use that tool
2. Restore the last full backup from **before** the mistake, with `MOVE` as above and `NORECOVERY`:

    ```sql
    RESTORE DATABASE [<new_name>] FROM DISK = N'<full_file>'
      WITH MOVE N'<data_name>' TO N'<folder>\<new_name>.mdf',
           MOVE N'<log_name>' TO N'<folder>\<new_name>.ldf',
           NORECOVERY, STATS = 10;
    ```

3. If you have a differential backup from before the mistake, restore the newest one with `NORECOVERY`
4. Restore **every** log backup after that, in order. Use the same stop time each time:

    ```sql
    RESTORE LOG [<new_name>] FROM DISK = N'<log_file>'
      WITH NORECOVERY, STOPAT = N'<yyyy-mm-ddThh:mm:ss>';
    ```

5. Bring it online:

    ```sql
    RESTORE DATABASE [<new_name>] WITH RECOVERY;
    ```

6. Check the data with its owner. Then copy back what's missing, or switch the app over

After `RECOVERY`, you can't add more log backups. If you did it too early, start again from the full backup.

## If the Server Is Lost

Install the same version of SQL Server, then restore the databases. You also need the logins, the jobs and any TDE certificate. If the old server still answers, first take a last log backup, called the [tail of the log](https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/tail-log-backups-sql-server).

## Get Back One Table

SQL Server can't restore a single table from a normal backup. Restore the database under a new name, then copy the rows you need.

## Verify

- Every database has a recent full backup, and log backups if it uses the full model
- The backups are copied somewhere else
- A test restore worked, and someone checked the data

## See also

- [SQL Server — Health checks](health-checks.md)
- [SQL Server — Scripts](scripts.md)
- [Restore to a point in time (microsoft.com)](https://learn.microsoft.com/en-us/sql/relational-databases/backup-restore/restore-a-sql-server-database-to-a-point-in-time-full-recovery-model)
