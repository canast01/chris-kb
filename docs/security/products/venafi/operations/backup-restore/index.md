---
tags:
  - operations
  - security
description: "Back up and restore Venafi: the SQL database and the encryption key, a lost server, a lost database, and what to check before it runs again."
---
# Venafi — Backup & Restore

<div class="kb-summary">
Back up the database and the encryption key. One without the other is useless.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
d: "SQL database"
k: "Encryption key"
b: "Backup storage"
v: "Another safe place"
r: "Restore needs both"
d -> b -> r
k -> v -> r
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- **Access:** SQL Server administrator for the database. The local master administrator of Venafi for the key
- **Changes:** a restore replaces live data. Ask vendor support if you aren't sure
- **Names:** replace anything in `<angle_brackets>` with your own value

## What to Back Up

!!! danger "Back up the encryption key too"
    Without the key, **nobody can read the private keys and passwords in the database**. Not even the vendor. Make sure that you have a copy **now**.

| What | How |
|---|---|
| SQL Server database | SQL Server backup, with test restores |
| **Software key** | [Export it](#export-the-software-key) |
| **HSM keys**, if you use an HSM | Venafi doesn't back these up. Use the steps of the HSM vendor |
| Connection details for the HSM and the database | Password vault |
| Password of the **local master administrator** | A password vault that works when Venafi is down. **You need it for every recovery** |
| Your own scripts, the web certificate and the license | Version control or a vault |

You don't need to export every private key. Each file would be one more secret to protect.

## Export the Software Key

1. On a Venafi server, open the **Configuration Console**.
2. Go to **Connectors > Software**, and choose **Export Key**.
3. Set a strong password. Spaces at the start or end count too.
4. Keep the file and the password in two places, and **both away from the database backup**.
5. Do it again each time the key changes.

## Back Up the Database

Use the recovery model **FULL**, and back up the log often. The vendor advises against *SIMPLE*, because you can lose data.

```sql
-- Full backup of the TPP database
BACKUP DATABASE [VenafiTPP]
TO DISK = N'\\backup-srv\Venafi\VenafiTPP_Full_20260508.bak'
WITH
    COMPRESSION,
    CHECKSUM,
    STATS = 10,
    NAME = N'VenafiTPP Full Backup';

-- Verify the backup is readable
RESTORE VERIFYONLY
FROM DISK = N'\\backup-srv\Venafi\VenafiTPP_Full_20260508.bak'
WITH CHECKSUM;
```

```sql
-- Run every 15–30 minutes in production
BACKUP LOG [VenafiTPP]
TO DISK = N'\\backup-srv\Venafi\VenafiTPP_Log_20260508_1400.bak'
WITH COMPRESSION, CHECKSUM;
```

### As a Job Each Night

```sql
-- BACKUP needs a fixed filename or a variable after DISK =. The old job joined text
-- there with +, which isn't valid, so it couldn't make backups. See:
-- https://learn.microsoft.com/sql/t-sql/statements/backup-transact-sql
-- Set up an alert for failures. Also check that new files arrive, and test restores.
-- Create a SQL Agent job to run the full backup nightly at 01:00
EXEC msdb.dbo.sp_add_job
    @job_name = N'Venafi TPP - Nightly Full Backup';

EXEC msdb.dbo.sp_add_jobstep
    @job_name = N'Venafi TPP - Nightly Full Backup',
    @step_name = N'Full backup',
    @subsystem = N'TSQL',
    @command = N'SET NOCOUNT ON;
DECLARE @file nvarchar(400) = N''\\backup-srv\Venafi\VenafiTPP_Full_''
    + CONVERT(char(8), GETDATE(), 112) + N''_''
    + REPLACE(CONVERT(char(8), GETDATE(), 108), N'':'', N'''') + N''.bak'';
BACKUP DATABASE [VenafiTPP] TO DISK = @file WITH COMPRESSION, CHECKSUM;
RESTORE VERIFYONLY FROM DISK = @file WITH CHECKSUM;';

EXEC msdb.dbo.sp_add_schedule
    @schedule_name = N'Venafi Daily 01:00',
    @freq_type = 4,
    @freq_interval = 1,
    @active_start_time = 010000;

EXEC msdb.dbo.sp_attach_schedule
    @job_name = N'Venafi TPP - Nightly Full Backup',
    @schedule_name = N'Venafi Daily 01:00';

EXEC msdb.dbo.sp_add_jobserver
    @job_name = N'Venafi TPP - Nightly Full Backup';
```

Set an alert for a failed **or missing** backup. Always On isn't a backup: it copies mistakes too.

## Test the Restore

1. Restore the newest backup in a **closed test network**.
2. Install a test server with the saved key.
3. Check that it can read the private key of a test certificate. A login page alone proves nothing.

!!! danger "Never let the copy reach your real CA or servers"
    It would renew and install certificates, as the real one does.

## Restore Procedure

!!! danger "Before you restore"
    - **Keep the old database and servers as they are**, until the new system has been checked
    - Have the key, the local master administrator and the connection details ready
    - Don't let two live copies run at the same time

### One Server Is Lost

The data is in the database, so you only need a new server:

1. Run the installer of the **same version** on a new server.
2. Follow the Configuration Console. Give it the saved software key, or the HSM details.
3. Connect it to the database.
4. Delete the old server in the Platforms tree, if it has another name.

### The Database Is Lost

1. Stop **all** Venafi services on **all** servers.
2. Restore the database:

```sql
-- First stop ALL of the product's services on ALL servers.
-- If the database is still there, back up the tail of the log and keep a copy.
-- Check every backup file, the file paths and the free space.
-- If SQL Server says the database already exists, STOP. Don't add REPLACE
-- until the old database is safe and the overwrite has been approved.
RESTORE DATABASE [VenafiTPP]
FROM DISK = N'\\backup-srv\Venafi\VenafiTPP_Full_20260508.bak'
WITH
    MOVE N'VenafiTPP'     TO N'C:\SQLData\VenafiTPP.mdf',
    MOVE N'VenafiTPP_log' TO N'C:\SQLLogs\VenafiTPP.ldf',
    NORECOVERY,           -- leave in restoring state if applying log backups
    STATS = 10;

-- Apply transaction log backups for point-in-time recovery
RESTORE LOG [VenafiTPP]
FROM DISK = N'\\backup-srv\Venafi\VenafiTPP_Log_20260508_1400.bak'
WITH NORECOVERY;

-- Final recovery
RESTORE DATABASE [VenafiTPP] WITH RECOVERY;
```

3. Give the database users their rights again.
4. Check the *service broker*. Logs and notifications need it:

```sql
SELECT is_broker_enabled FROM sys.databases WHERE name = N'VenafiTPP';
```

5. If the answer is `0`, check that all Venafi services are still stopped. Then run `ALTER DATABASE [VenafiTPP] SET ENABLE_BROKER`.
6. Start **one** server, and go on with the checks below.

### The HSM Connection Is Broken

Open the Configuration Console. It shows an error. **Only repair the HSM connection there, and do nothing else** until it works.

## Before You Start the Other Servers

- [ ] The services run, and the log shows no new errors
- [ ] It can read the private key of a test certificate
- [ ] Users can sign in, and see only what they should see
- [ ] A test certificate from each CA works
- [ ] **What happened after the backup?** Compare with your CA. Venafi doesn't know about certificates that were made after it

Then start the other servers, one by one.

## A Second Data Center

- The vendor advises at least **two servers**, and SQL Server *Always On*
- Servers in the second data center can wait in **standby mode**. Only the vendor's Professional Services can set this up
- Before you switch: make sure that the first site is off, and **can't start again by itself**

## Verify

- The backup file is new, and its size looks normal
- The saved key belongs to **this** database. Only a test restore proves it
- At least two people know where the key and its password are

## See also

- [Encryption](../../security/encryption/index.md)
- [Vendor: recovery steps](https://docs.venafi.com/Docs/current/TopNav/Content/TPP-DisasterRecovery/cco-tpp-DisasterRecovery-overview.php)
- [Vendor: back up the software key](https://docs.venafi.com/Docs/current/TopNav/Content/Install/t_software_key_backup_tpp.php)
- [Vendor: broken HSM connection](https://docs.venafi.com/Docs/current/TopNav/Content/TPP-DisasterRecovery/r-tpp-DisasterRecovery-HSMRecovery.php)
