---
tags:
  - windows
  - operations
description: "Install SQL Server cumulative updates, upgrade to a new version, update availability group replicas in the right order, and go back."
---
# SQL Server — Install & Upgrade

<div class="kb-summary">
Install updates or move to a new version of SQL Server, with a tested way back.

*Applies to: SQL Server 2019, 2022 and 2025 on Windows Server*
</div>

```d2
direction: down
a: "Update each secondary"
b: "Check that they are in sync"
c: "Fail over to an updated secondary"
d: "Update the old primary"
e: "Check that everything is in sync"
a -> b
b -> c
c -> d
d -> e
```

!!! note "What was checked"
    The facts come from [Microsoft's SQL Server documentation](https://learn.microsoft.com/en-us/sql/sql-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** local administrator on the server and `sysadmin` in SQL Server
- **Changes:** get approval, agree on a time, and check that you have a tested backup
- **Names:** replace anything in `<angle brackets>` with your own value

## Which Versions You Can Upgrade

You can upgrade to **SQL Server 2025** directly from:

- 2014 or 2016, with Service Pack 3
- 2017, 2019 or 2022

You don't have to go through each version in between. SQL Server 2025 needs Windows Server 2019 or later. For other versions, see [Microsoft's upgrade tables](https://learn.microsoft.com/en-us/sql/database-engine/install-windows/supported-version-and-edition-upgrades-2025).

See [Version history](../release-notes.md) for the current updates.

## Install a Cumulative Update

1. Read the update's page for known problems
2. Try it on a test server first
3. Back up every database, including `master` and `msdb`
4. Check whether Windows is waiting for a restart. If it is, restart first
5. Run the update. SQL Server stops while it installs
6. Check the version:

    ```sql
    SELECT SERVERPROPERTY('ProductVersion') AS version,
           SERVERPROPERTY('ProductUpdateLevel') AS update_level;
    ```

You can remove a cumulative update in Windows, under **Installed updates**.

## Update an Availability Group

1. Take full backups, run `DBCC CHECKDB`, and practice a failover
2. Set automatic failover to **manual** on every replica
3. Update the remote secondaries first, then the local ones, one at a time
4. Wait until the replica you'll fail over to is `SYNCHRONIZED`
5. [Fail over](procedures.md#fail-over-an-availability-group) to it
6. Update the old primary. **Never update the primary first**
7. Check that every database is synchronizing. If one is suspended, resume it
8. Turn automatic failover back on

For a new version, the databases stop syncing to older replicas after the failover, and readable secondaries can't be read for a while. Finish all the replicas in the same window.

## Upgrade to a New Version

Moving to a **new server** is safer than upgrading in place, because the old server stays as your way back.

**On a new server:**

1. Install the new version and its latest update
2. Copy the logins, jobs, linked servers, settings and certificates
3. Restore the databases, and test the apps
4. On the day, stop the apps, take the last log backup and restore it
5. Point the apps at the new server, and turn off the old databases

**In place:** run `setup.exe` from the new version and choose **Installation**, then **Upgrade**. The old version is gone afterwards.

## After a Version Upgrade

Databases keep their old compatibility level, so queries behave much as before. Change it later:

1. Turn on Query Store, and let it record a normal period of work
2. Raise the level for one database: 160 for 2022, or 170 for 2025

    ```sql
    ALTER DATABASE [<database>] SET COMPATIBILITY_LEVEL = 170;
    ```

3. Look for slower queries in Query Store. If there's a problem, set the old level again

## Go Back

- **Cumulative update:** remove it
- **New version:** you **can't** restore or attach the upgraded databases on the old version. You need the backups from before the upgrade, or the old server

Anything written after the upgrade is lost when you go back. Agree with the owner on how long you can still do that.

## Verify

- The version is right, and every database is `ONLINE`
- SQL Agent is running, and its jobs work
- The apps work, and a new full backup finished

## See also

- [SQL Server — Backup and restore](backup-restore.md)
- [SQL Server — Procedures](procedures.md)
- [Update availability group replicas (microsoft.com)](https://learn.microsoft.com/en-us/sql/database-engine/availability-groups/windows/upgrading-always-on-availability-group-replica-instances)
