---
tags:
  - operations
  - security
description: "Venafi TPP state lives in two places: the SQL Server database and the application configuration on the TPP server. Both must be backed up and restorable..."
---
# Venafi — Backup & Restore

<div class="kb-summary">
Venafi TPP state lives in two places: the SQL Server database and the application configuration on the TPP server. Both must be backed up and restorable independently. This page covers the full backup lifecycle, restore procedure, DR failover, and post-restore validation.

*Applies to: Venafi TLS Protect*
</div>

---

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

participant "Source\n(Backup Restore)" as SRC
participant "Backup Engine" as ENG
participant "Target / Vault" as TGT

SRC -> ENG: What to Back Up
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Backup Workflow
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: SQL Server Database Backup
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Application Configuration Backup
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Certificate and Key Backup
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done
SRC -> ENG: Restore Procedure
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done

@enduml
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## What to Back Up

!!! danger "Back up the encryption key too"
    If you use software encryption, **you can't access the data in the database without the
    key**. By default, the same key also protects certificate private keys, saved
    credentials and SSH keys. Our old list left it out. **Make sure you have a copy now.**

Venafi Trust Protection Platform is now called **Trust Protection Foundation**. This is based on the 26.1 guides, so use the ones for your version.

| What | Why you need it | How to back it up |
|---|---|---|
| SQL Server database | Settings, certificates, saved private keys and credentials | SQL Server backup, with test restores |
| **Software encryption key** | Needed to access the data and rebuild a server | Export it (see below). Keep it and its password apart from the database backup |
| **HSM keys** | Needed if you use hardware encryption | **The product doesn't back these up.** Use the HSM vendor's steps |
| HSM connection details | Needed to rebuild a server that uses an HSM | Password vault |
| Local master administrator login | Needed for disaster recovery | Emergency access in a password vault that works when Venafi is down |
| Database connection details | Needed to recover the database | Password vault |
| Custom scripts, web certificate and license | Needed to rebuild your setup | Protected version control, vault or backups |

**Export the software key:** open the **Configuration Console** on the server, then go to **Connectors > Software > Export Key**. Set a strong password. Make a new copy **every time the key changes**. See "Backing up the software encryption key" in the [Administration Guide](https://docs.paloaltonetworks.com/trust-protection-foundation/Docs/26.1PDF/Administration_Guide.pdf).

---

## Backup Workflow

1. Back up the SQL Server database and its logs.
2. Export the software encryption key **every time it changes**. For an HSM, use the vendor's backup steps.
3. Keep the key and its password apart from the database backups, and protect them all.
4. Set up alerts for failed or missing backups.
5. **Test a restore in an isolated environment.** With approval, check that it can read a protected private key. Don't let it connect to your live CAs or servers.

---

## SQL Server Database Backup

### Full Database Backup (T-SQL)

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

### Transaction Log Backup (for point-in-time recovery)

```sql
-- Run every 15–30 minutes in production
BACKUP LOG [VenafiTPP]
TO DISK = N'\\backup-srv\Venafi\VenafiTPP_Log_20260508_1400.bak'
WITH COMPRESSION, CHECKSUM;
```

### SQL Server Agent Job — Automated Backup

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

### SQL Server Always On (HA/DR alternative)

For production environments, use SQL Server Always On Availability Groups as the primary DR mechanism for the database:

```sql
-- Check AG health
SELECT
    ag.name                  AS AGName,
    ar.replica_server_name   AS Replica,
    ars.role_desc            AS Role,
    ars.synchronization_health_desc AS SyncHealth
FROM sys.availability_groups ag
JOIN sys.availability_replicas ar ON ag.group_id = ar.group_id
JOIN sys.dm_hadr_availability_replica_states ars ON ar.replica_id = ars.replica_id;
```

---

## Application Configuration Backup

### Back Up TPP Configuration Files

Don't use our old script. It stopped a service name that isn't in the [Administration Guide](https://docs.paloaltonetworks.com/trust-protection-foundation/Docs/26.1PDF/Administration_Guide.pdf), and it could say the backup was complete **even if a file failed to copy**.

Keep your custom scripts in protected version control, and record your install choices, IIS settings and server roles. To rebuild a server, use the installer (see [Restore](#restore-procedure)). Don't copy old program files over a new install.

### Export Policy XML via TPP API

We couldn't confirm the old export, and it put a password in the command. **Don't rely on it as a backup.** Use the database backup and the encryption key. If you need a separate copy of your policies, ask vendor support for a supported method.

---

## Certificate and Key Backup

Don't export every private key as a backup. Each exported file is another secret to protect. Use the database backup and its encryption key instead.

The old example mixed PowerShell and Bash commands, so it wouldn't work as written. It also had a password in it. If you need one certificate and its key, get approval and use the steps for your version. Let the tool ask for the password, and protect the file until you can delete it safely.

---

## Restore Procedure

!!! danger "Before you restore"
    - Contact vendor support if you're not sure. Venafi Trust Protection Platform is now called **Trust Protection Foundation**. This is based on the 26.1 guides, so use the ones for your version.
    - Make sure you have the **right encryption key**, the local master administrator
      login, and the database and HSM connection details.
    - **Keep the old database and servers unchanged** until the restored system has been
      checked. Back up the tail of the log if you can.
    - Don't let two live copies of the system run at once. Both could renew or replace
      certificates.

See "Disaster recovery operations" in the [Installation Guide](https://docs.paloaltonetworks.com/trust-protection-foundation/Docs/26.1PDF/Installation_Guide.pdf).

### Step 1 — Restore the SQL Database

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

### Step 2 — Restore Application Configuration

**After restoring the database:**

1. Restore the database users' access.
2. Check the service broker, which logging and notifications need:

```sql
SELECT is_broker_enabled FROM sys.databases WHERE name = N'VenafiTPP';
```

3. If the result is `0`, make sure **all of the product's services on all servers** are stopped. Then run `ALTER DATABASE [VenafiTPP] SET ENABLE_BROKER`. If SQL Server reports an error, stop and ask for help.

**If you lost a server:** run the installer on a new one and follow the Configuration Console. Use the saved software key or your HSM connection details, then connect to the database. **Don't copy old program or IIS files over the new install.** See the [Installation Guide](https://docs.paloaltonetworks.com/trust-protection-foundation/Docs/26.1PDF/Installation_Guide.pdf).

### Step 3 — Update SQL Connection String

Don't edit the connection settings in a file. The guide says its command-line tool **isn't for moving to another database**, and it doesn't check whether the details are right. Follow the steps for your version, or ask vendor support. The Configuration Console checks the database connection and HSM PIN. See the [Installation Guide](https://docs.paloaltonetworks.com/trust-protection-foundation/Docs/26.1PDF/Installation_Guide.pdf).

### Step 4 — Start TPP and Validate

1. Start **one** server first. Check its services in the Configuration Console, then check the system status dashboard and logs.
2. **Check that the encryption key works:** with approval, use a test certificate to confirm that the system can read a protected private key. A login page alone doesn't prove this.
3. Check users, policies, CA connections, logging and notifications.
4. Look for renewals, installations or revocations **that happened after the backup was made**. Compare them with your CA and servers before you let the system make any changes.
5. Then start the other servers, one at a time.

---

## DR Failover Steps

Follow a plan that has been tested for your version and setup. The guide recommends at least **two servers**, and SQL Server Always On for the database. Standby mode is set up with the vendor's Professional Services.

1. Make sure the main site is offline and **can't start working again by itself**.
2. Check how current the DR database is, and what could be missing.
3. Fail over or restore the database, using the steps above.
4. Check that the DR servers have the **same encryption key** or HSM access, then start one.
5. Run every check below before you change DNS or the load balancer.
6. Use a tested plan to switch back, so no changes are lost.

See "Disaster recovery operations" in the [Installation Guide](https://docs.paloaltonetworks.com/trust-protection-foundation/Docs/26.1PDF/Installation_Guide.pdf).

---

## Post-Restore Validation

| Check | Command / Action | Expected Result |
|---|---|---|
| TPP web UI accessible | Browse to `https://tpp.corp.example.com` | Login page displayed |
| Encryption key works | With approval, check a test certificate's private key | The system can read it |
| Policy tree intact | Web UI → Policy tree | All Policy Folders visible |
| Certificates listed | `GET /vedsdk/certificates/` | Certificates returned |
| CA connectors functional | Web UI → Platforms → CA status | Status: Connected |
| Discovery engine operational | Web UI → Discovery | Last scan date current |
| Audit log continuous | Web UI → Monitor → Log | No gaps in log entries |
| License valid | Web UI → Administration → License | Expiry date correct |

For a read-only check that the API and login work, run `venafi-expiry-report.py` from the [Scripts](../scripts/) page. Alert on exit codes 2 and 3. It doesn't check the encryption key, so do that check too.

---

## Backup Schedule Reference

| Item | Frequency | Retention | Method |
|---|---|---|---|
| SQL Full Backup | Daily at 01:00 | 30 days | SQL Agent job |
| SQL Log Backup | Every 15 minutes | 7 days | SQL Agent job |
| **Encryption keys** | At setup, and **every time they change** | As long as any backup needs them | Export Key or HSM vendor, kept apart from the database |
| Adaptable App scripts | On change | Versioned, 1 year | Git repository |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [Venafi — Procedures](../procedures/)
- [Venafi — Health Checks](../health-checks/)
- [Venafi — CLI Reference](../cli-reference/)
- [Venafi — Scripts](../scripts/)
- [Venafi — Install and Upgrade](../install-upgrade/)
- [Venafi — Common Issues](../../troubleshooting/common-issues/)
