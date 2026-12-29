---
tags:
  - windows
  - operations
description: "SQL Server command reference: sqlcmd, the SqlServer PowerShell module, bcp, SQL Agent jobs and useful read-only queries."
---
# SQL Server — CLI Reference

<div class="kb-summary">
The everyday SQL Server commands, how to connect safely, and which ones can hurt a live database.

*Applies to: SQL Server 2019, 2022 and 2025 on Windows Server*
</div>

```d2
direction: down
q: "What do you need to do?" {shape: diamond}
a: "sqlcmd"
b: "PowerShell"
c: "bcp"
d: "Management Studio"
q -> a: "Run a quick query"
q -> b: "Automate"
q -> c: "Copy table data"
q -> d: "Work in a window"
```

!!! note "What was checked"
    The facts come from [Microsoft's SQL Server documentation](https://learn.microsoft.com/en-us/sql/sql-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** a Windows login that can connect to SQL Server
- **Changes:** most steps only read. Get approval, and agree on a time, before you change anything
- **Names:** replace anything in `<angle brackets>` with your own value

## sqlcmd

```cmd
sqlcmd -S <server> -E -Q "SELECT @@SERVERNAME, @@VERSION"
sqlcmd -S <server>\<instance> -E -d <database> -b -i script.sql -o output.txt
```

| Option | What it does |
|---|---|
| `-E` | Logs in with your Windows account. Use this when you can |
| `-U <login>` | Logs in with a SQL login, and **asks for the password** |
| `-b` | Stops with an error code if a statement fails. Use it in scripts |
| `-C` | Trusts any server certificate |

- Never put a password after `-P`. Other people can see it in the process list and history
- Newer versions encrypt by default. If you see "certificate chain was issued by an authority that is not trusted", [install a trusted certificate](../security/encryption.md#encrypt-connections). `-C` hides the error, but then you can't be sure it's the right server

## PowerShell

```powershell
Install-Module -Name SqlServer -Scope CurrentUser
Invoke-Sqlcmd -ServerInstance "<server>" -Database "master" -Query "SELECT @@VERSION AS version"
```

Take an extra backup that doesn't upset the normal backup schedule:

```powershell
Backup-SqlDatabase -ServerInstance "<server>" -Database "<database>" `
  -BackupFile "<folder>\<database>_copy.bak" -CopyOnly -Checksum -CompressionOption On
```

`<folder>` is a folder on the **SQL Server**, not on your computer. The SQL Server service account must be able to write there.

## bcp

```cmd
bcp <database>.dbo.<table> out <file>.dat -n -S <server> -T
bcp <database>.dbo.<table> in <file>.dat -n -S <server> -T -b 10000
```

!!! warning "Loading adds rows"
    `bcp in` adds to the rows that are already there. By default it doesn't check foreign keys or run triggers. Load into an empty copy of the table first.

`-n` keeps the data types. A plain CSV export doesn't put quotes around text, so a comma in the data can break it.

## Useful Read-Only Queries

Who is running what:

```sql
SELECT r.session_id, s.login_name, s.host_name, DB_NAME(r.database_id) AS db,
       r.status, r.wait_type, r.blocking_session_id,
       r.total_elapsed_time / 1000 AS seconds, LEFT(t.text, 100) AS query
FROM sys.dm_exec_requests AS r
JOIN sys.dm_exec_sessions AS s ON s.session_id = r.session_id
CROSS APPLY sys.dm_exec_sql_text(r.sql_handle) AS t
WHERE s.is_user_process = 1 AND r.session_id <> @@SPID
ORDER BY r.total_elapsed_time DESC;
```

The state of every database:

```sql
SELECT name, state_desc, recovery_model_desc, log_reuse_wait_desc
FROM sys.databases ORDER BY name;
```

## SQL Agent Jobs

```sql
EXEC msdb.dbo.sp_help_job @job_name = N'<job>';
EXEC msdb.dbo.sp_help_jobhistory @job_name = N'<job>';
```

`EXEC msdb.dbo.sp_start_job @job_name = N'<job>';` starts a job. **Read what the job does first.** The command comes back at once, so check the history to see whether the job worked.

## Verify

- `@@SERVERNAME` shows the server you expected
- A backup or copy finished with no errors
- A copied table has the row count you expected

## See also

- [SQL Server — Procedures](procedures.md)
- [SQL Server — Backup and restore](backup-restore.md)
- [sqlcmd (microsoft.com)](https://learn.microsoft.com/en-us/sql/tools/sqlcmd/sqlcmd-utility)
