---
tags:
  - windows
  - operations
description: "SQL Server scripts: a checked nightly backup, a blocking alert, an availability group report, database sizes and index maintenance."
---
# SQL Server — Scripts

<div class="kb-summary">
Small scripts and reports for backups, blocking, availability groups and database sizes.

*Applies to: SQL Server 2019, 2022 and 2025 on Windows Server*
</div>

```d2
direction: down
a: "Back up each database"
b: "Check each file"
q: "Did all of them work?" {shape: diamond}
c: "Remove old backups"
d: "Stop, and keep the old backups"
a -> b
b -> q
q -> c: "Yes"
q -> d: "No"
```

!!! note "What was checked"
    The facts come from [Microsoft's SQL Server documentation](https://learn.microsoft.com/en-us/sql/sql-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** one account for backups and one for monitoring, each with only the rights it needs
- **Changes:** test each script on a test server first. The backup script **deletes old backups**
- **Names:** replace anything in `<angle brackets>` with your own value

## Nightly Full Backup

This removes old backups only after every new one worked. Run it on the SQL Server itself.

```powershell
#Requires -Modules SqlServer
$ErrorActionPreference = 'Stop'
$Server   = 'localhost'
$Root     = 'D:\Backup\SQL'
$KeepDays = 14
$Folder   = Join-Path $Root (Get-Date -Format 'yyyy-MM-dd_HHmm')

if (-not (Test-Path $Root)) { throw "Backup folder $Root is missing" }
New-Item -ItemType Directory -Path $Folder | Out-Null

$Databases = Invoke-Sqlcmd -ServerInstance $Server -AbortOnError -Query @"
SELECT name FROM sys.databases
WHERE state_desc = 'ONLINE' AND name <> 'tempdb' AND source_database_id IS NULL
"@
if (-not $Databases) { throw 'No databases found' }

foreach ($Db in $Databases) {
    $File = Join-Path $Folder "$($Db.name).bak"
    Backup-SqlDatabase -ServerInstance $Server -Database $Db.name -BackupFile $File `
        -CompressionOption On -Checksum
    $Path = $File.Replace("'", "''")
    Invoke-Sqlcmd -ServerInstance $Server -AbortOnError -QueryTimeout 0 `
        -Query "RESTORE VERIFYONLY FROM DISK = N'$Path' WITH CHECKSUM"
    Write-Output "OK: $File"
}

# Runs only if everything above worked, and only touches folders this script made
Get-ChildItem $Root -Directory |
    Where-Object { $_.Name -match '^\d{4}-\d{2}-\d{2}_\d{4}$' -and
                   $_.CreationTime -lt (Get-Date).AddDays(-$KeepDays) } |
    Remove-Item -Recurse
```

- If the connection fails with a certificate error, [install a trusted certificate](../security/encryption.md#encrypt-connections)
- This only takes full backups. Databases in the full recovery model also need [log backups](backup-restore.md#take-a-backup)
- In an availability group, run it on the primary. Before SQL Server 2025, a secondary can't take a normal full backup
- Copy the backups to another place, and test a restore
- Get an alert when the script fails **and** when it doesn't run at all

Many teams use [Ola Hallengren's free scripts](https://ola.hallengren.com/) instead. They cover backups, `DBCC CHECKDB` and indexes.

## Blocking Alert

Run this as a SQL Agent job every few minutes. It needs Database Mail:

```sql
IF EXISTS (
  SELECT 1 FROM sys.dm_exec_requests
  WHERE blocking_session_id <> 0 AND wait_time > 300000
)
BEGIN
  DECLARE @msg nvarchar(max) =
    N'A session has been blocked for more than 5 minutes on '
    + CONVERT(nvarchar(256), SERVERPROPERTY('ServerName'));
  EXEC msdb.dbo.sp_send_dbmail
    @profile_name = N'<mail_profile>',
    @recipients = N'<team_address>',
    @subject = N'SQL Server: blocking',
    @body = @msg;
END;
```

It sends a message on every run until the blocking ends.

## Availability Group Report

Run this on the primary:

```sql
SELECT ag.name AS ag_name, ar.replica_server_name, rs.role_desc,
       rs.connected_state_desc, DB_NAME(drs.database_id) AS db,
       drs.synchronization_state_desc,
       drs.log_send_queue_size AS send_queue_kb,
       drs.redo_queue_size AS redo_queue_kb
FROM sys.availability_groups AS ag
JOIN sys.availability_replicas AS ar ON ar.group_id = ag.group_id
JOIN sys.dm_hadr_availability_replica_states AS rs ON rs.replica_id = ar.replica_id
LEFT JOIN sys.dm_hadr_database_replica_states AS drs ON drs.replica_id = ar.replica_id
ORDER BY ag.name, ar.replica_server_name;
```

## Database Sizes

All databases on the server:

```sql
SELECT DB_NAME(database_id) AS db, type_desc,
       SUM(CAST(size AS bigint)) / 128 AS size_mb
FROM sys.master_files
GROUP BY database_id, type_desc
ORDER BY size_mb DESC;
```

Free space inside the files of one database. Run it in that database:

```sql
SELECT name, type_desc, size / 128 AS size_mb,
       (size - CAST(FILEPROPERTY(name, 'SpaceUsed') AS int)) / 128 AS free_mb
FROM sys.database_files;
```

## Verify

- The newest backup folder has a file for every database
- A test alert reached the right people
- Each report matches what you see in Management Studio

## See also

- [SQL Server — Procedures](procedures.md)
- [SQL Server — Backup and restore](backup-restore.md)
- [SQL Server — Health checks](health-checks.md)
