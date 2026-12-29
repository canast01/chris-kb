---
tags:
  - deployment
  - windows
search:
  boost: 1.5
description: "Install SQL Server on Windows Server: get ready, run setup, set memory and tempdb, open the firewall, and test it."
---
# SQL Server — Initial Deployment

<div class="kb-summary">
Install SQL Server on Windows Server, set it up safely, and prove that the app can connect.

*Applies to: SQL Server 2019, 2022 and 2025 on Windows Server*
</div>

```d2
direction: down
a: "Prepare the server and disks"
b: "Run setup"
c: "Install the latest update"
d: "Set memory and network"
e: "Add the app's login"
f: "Set up and test backups"
a -> b
b -> c
c -> d
d -> e
e -> f
```

!!! note "What was checked"
    The facts come from [Microsoft's SQL Server documentation](https://learn.microsoft.com/en-us/sql/sql-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** local administrator on a new server, and rights to add service accounts in AD
- **Changes:** get approval, and check that DNS and time sync work first
- **Names:** replace anything in `<angle brackets>` with your own value

## Get Ready

- Choose a version your app supports. SQL Server 2025 needs Windows Server 2019 or later
- Choose the edition. **Developer edition isn't licensed for production**
- Install all Windows updates, and restart
- Make separate volumes for data, logs, `tempdb` and backups. Microsoft suggests 64 KB blocks for data and log volumes
- Create [service accounts](../security/authentication.md#use-a-gmsa-for-the-service) for SQL Server and SQL Agent

## Run Setup

Run `setup.exe` from the installation media, then choose **Installation** and a new stand-alone installation.

| Page | What to choose |
|---|---|
| Feature Selection | **Database Engine Services** only, unless the app needs more |
| Instance Configuration | The default instance, unless you need several |
| Server Configuration | Your service accounts, and **Automatic** for SQL Agent |
| Collation | What the app's vendor asks for. **It's hard to change later** |
| Database Engine Configuration | Windows Authentication, and an **AD group** as administrators |
| Data Directories, TempDB and Memory | Your volumes, and the recommended memory value |

Then:

1. Install the [latest cumulative update](../operations/install-upgrade.md#install-a-cumulative-update)
2. Install [SQL Server Management Studio](https://learn.microsoft.com/en-us/ssms/install/install) on an admin computer. It's a separate download

## Set the Memory

Microsoft's starting point is **75%** of the memory that nothing else needs. For a server with 64 GB that only runs SQL Server:

```sql
EXEC sp_configure 'show advanced options', 1; RECONFIGURE;
EXEC sp_configure 'max server memory (MB)', 49152; RECONFIGURE;
EXEC sp_configure 'show advanced options', 0; RECONFIGURE;
```

This works at once, without a restart. Check that Windows still has enough free memory when the server is busy.

Setup also suggests values for `tempdb` files and for parallel queries (MAXDOP). Keep them unless you've measured a problem.

## Open the Network

TCP may be turned off in some editions, such as Developer and Express. Turn on **TCP/IP** in SQL Server Configuration Manager, under **SQL Server Network Configuration**, then restart SQL Server.

Allow only the app's network:

```powershell
New-NetFirewallRule -DisplayName "SQL Server (app servers)" -Direction Inbound `
  -Protocol TCP -LocalPort 1433 -RemoteAddress 10.0.1.0/24 -Action Allow
```

A named instance uses a port that can change. Give it a fixed port first.

## Secure It

1. Install a [certificate](../security/encryption.md#encrypt-connections)
2. Go through [Hardening](../security/hardening.md)
3. Add the app's login. See [Give access](../security/access-control.md#give-access)

## Set Up Backups

Do this **before** the app goes live. Follow [Backup and restore](../operations/backup-restore.md), and test a restore. Also schedule [`DBCC CHECKDB`](../operations/procedures.md#check-a-database-for-damage).

## Verify

From the app server:

```powershell
Test-NetConnection <server> -Port 1433
sqlcmd -S <server> -E -Q "SELECT @@SERVERNAME, @@VERSION"
```

- Both work, without the `-C` option
- SQL Server and SQL Agent start by themselves after a reboot
- A backup finished, and a test restore worked

## See also

- [SQL Server — Procedures](../operations/procedures.md)
- [SQL Server — Hardening](../security/hardening.md)
- [Install from the wizard (microsoft.com)](https://learn.microsoft.com/en-us/sql/database-engine/install-windows/install-sql-server-from-the-installation-wizard-setup)
