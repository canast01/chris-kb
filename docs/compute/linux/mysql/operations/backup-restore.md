---
tags:
  - linux
  - operations
description: "Back up MySQL with mysqldump or Percona XtraBackup, keep the binary logs, test a restore and recover to a point in time."
---
# MySQL / MariaDB — Backup Restore

<div class="kb-summary">
Back up a MySQL server, prove the backup works, and go back to just before a mistake.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "Full backup"
b: "Copy the binary logs too"
c: "Keep them in another place"
d: "Restore on a test server"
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
    The facts come from the [MySQL 9.7 manual](https://dev.mysql.com/doc/refman/9.7/en/) and Percona's guides. Nothing here was run on a production server. **MariaDB is a different product now**, and some of these commands don't work there.

## Before you begin

- **Access:** a backup account, and a separate test server for restores
- **Changes:** backups add load. **A restore replaces data**, so never test one on a live server
- **Names:** replace anything in `<angle brackets>` with your own value

## Pick a Method

| Method | Good for | Watch out for |
|---|---|---|
| `mysqldump` | Small databases, or moving to a new version | Restores can take hours |
| Percona XtraBackup | Large servers | Its version must match MySQL's: 8.4 for 8.4, and 9.7 for 9.7 |
| MySQL Enterprise Backup | Large servers | Needs a paid MySQL edition |

The **binary log** records every change. With a full backup and every binary log after it, you can go back to a point in time. It's on by default.

## Take a Full Backup

With `mysqldump`:

```bash
mysqldump --login-path=<name> --single-transaction --source-data=2 \
  --routines --events --all-databases > full.sql
tail -1 full.sql
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`--source-data=2` writes the binary log position into the file, near the top. You need it to go back to a point in time.

With XtraBackup, run as a Linux user who can read the data folder:

```bash
xtrabackup --backup --target-dir=<empty_folder>
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

The last line should say `completed OK!`. If tables are encrypted, **back up the keyring separately**. Without it, the backup can't be read.

Copy the binary logs to another server often. If they're only on the database server, you lose them with it.

## Test a Restore

Use a **separate test server** with the same MySQL version and nothing you need on it. Keep it away from the apps, and don't let it connect to the live server as a replica.

For XtraBackup:

1. Check the host name. Check that MySQL is stopped and its data folder is empty
2. Prepare the backup, and wait for `completed OK!`:

    ```bash
    xtrabackup --prepare --target-dir=<backup_folder>
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

3. Copy it back and fix the owner:

    ```bash
    hostname
    sudo xtrabackup --copy-back --target-dir=<backup_folder>
    sudo chown -R mysql:mysql <data_folder>
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

4. Start MySQL. Compare tables, row counts and the newest records with what you expect
5. Write down the date and how long it took. That's your real recovery time

For a dump file, load it into the empty test server with `mysql < full.sql`.

## Go Back to a Point in Time

Do this on a new server, not on top of the damaged one.

1. Restore the last full backup from before the mistake
2. Find the position in the full backup: in the `CHANGE REPLICATION SOURCE` line of a dump, or in XtraBackup's `xtrabackup_binlog_info` file
3. Find the mistake in the binary log. Times are only good for finding the right place:

    ```bash
    mysqlbinlog --base64-output=DECODE-ROWS --verbose \
      --start-datetime="<just_before>" --stop-datetime="<just_after>" <binlog_file> | less
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

4. Note the position where the bad transaction starts
5. Write the changes to a file, and read it before you use it:

    ```bash
    mysqlbinlog --start-position=<from_backup> --stop-position=<before_mistake> \
      <first_binlog> <last_binlog> > replay.sql
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

6. Load the file on the **new** server, then check the data

List every binary log in order, in **one** command. The start position is for the first file and the stop position is for the last one.

## Get Back One Table

Restore to a test server first. Then dump just that table with `mysqldump <database> <table>`, load it into a **new** database on the live server, and copy the rows you need.

## Verify

- The newest backup ended with `Dump completed` or `completed OK!`
- The binary logs are copied somewhere else
- A test restore worked, and someone checked the data

## See also

- [MySQL — Procedures](procedures.md)
- [MySQL — Health checks](health-checks.md)
- [Percona XtraBackup guide](https://docs.percona.com/percona-xtrabackup/9.7/)
