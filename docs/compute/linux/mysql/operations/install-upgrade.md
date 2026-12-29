---
tags:
  - linux
  - operations
description: "Upgrade MySQL: which versions you can move between, the MySQL Shell upgrade checker, in-place upgrades, replicas and how to go back."
---
# MySQL — Install & Upgrade

<div class="kb-summary">
Install an update, or move from MySQL 8.0 to 8.4 to 9.7, with a tested way back.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
direction: right
a: "5.7"
b: "8.0"
c: "8.4 LTS"
d: "9.7 LTS"
a -> b
b -> c
c -> d
```

!!! note "What was checked"
    The facts come from the [MySQL 9.7 manual](https://dev.mysql.com/doc/refman/9.7/en/) and Percona's guides. Nothing here was run on a production server. **MariaDB is a different product now**, and some of these commands don't work there.

## Before you begin

- **Access:** root on the server and a MySQL admin account
- **Changes:** get approval, agree on a time, and check that you have a tested backup
- **Names:** replace anything in `<angle brackets>` with your own value

## Which Versions You Can Move Between

**You can't skip a long-term (LTS) version.** From 8.0, go to 8.4 first, and then to 9.7. From 5.7, start with 8.0.

| Move | Can you do it in place? |
|---|---|
| 8.4.x to a newer 8.4.x | Yes |
| 8.0 to 8.4 | Yes |
| 8.4 to 9.7 | Yes |
| 8.0 to 9.7 | **No.** Do it in two steps |

See [Version history](../release-notes.md) for the current releases.

## Get Ready

1. Practice the whole upgrade on a copy of the server, and time it
2. Check that your apps and drivers support the new version
3. Run MySQL Shell's upgrade checker. Use a MySQL Shell that's at least as new as the version you're going to:

    ```bash
    mysqlsh -- util check-for-server-upgrade <user>@<host>:3306 --target-version=8.4.0
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

4. Fix every error it reports, and read the warnings
5. Find accounts that still use the old login method. It's off by default in 8.4, and **gone from 9.0**:

    ```sql
    SELECT user, host, plugin FROM mysql.user WHERE plugin = 'mysql_native_password';
    ```

6. Take a full backup, and test it

## Upgrade in Place

This is for RHEL with MySQL's own packages. First point the package source at the version you want.

```bash
sudo systemctl stop mysqld
sudo dnf upgrade 'mysql-community-*'
sudo systemctl start mysqld
sudo tail -50 /var/log/mysqld.log
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

On Ubuntu, the service is called `mysql`, and the log is usually `/var/log/mysql/error.log`.

MySQL upgrades its own system tables when it starts. **Don't stop it while that's running.** Wait for `ready for connections` in the log.

## Upgrade Servers with Replicas

1. Upgrade the replicas first, one at a time. A newer replica can follow an older source, but not the other way round
2. Check that each one is replicating again
3. Switch the apps to an upgraded replica. See [Fail over](procedures.md#fail-over-to-a-replica)
4. Upgrade the old source, and bring it back as a replica

## Go Back

- **Within 8.4 or within 9.7:** you can install the older package again
- **From 9.7 to 8.4, or 8.4 to 8.0:** the data files can't be reused. Restore the backup you took before the upgrade, or load a dump into the old version

A restored backup doesn't have anything written after the upgrade. Agree with the owner on how long you can still go back.

## Verify

- `SELECT VERSION();` shows the new version
- The error log has no new errors, and the apps work
- Replicas are running, and a new full backup finished

## See also

- [MySQL — Backup and restore](backup-restore.md)
- [MySQL — Deploy](../deploy/index.md)
- [Upgrade paths (mysql.com)](https://dev.mysql.com/doc/refman/9.7/en/upgrade-paths.html)
