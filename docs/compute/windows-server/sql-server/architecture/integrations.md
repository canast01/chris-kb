---
tags:
  - architecture
  - windows
  - sql-server
description: "Connect apps and tools to SQL Server safely: drivers, encryption, linked servers, SSIS, reporting and monitoring."
---
# SQL Server — Integrations

<div class="kb-summary">
How apps, other SQL Servers, reporting and monitoring tools connect to SQL Server safely.

*Applies to: SQL Server 2019 / 2022 / 2025*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
app: "Apps"
mon: "Monitoring"
sql: "SQL Server"
rem: "Other SQL Server"
rep: "Reports, SSIS"
app -> sql: "driver + TLS"
mon -> sql: "read-only login"
rep -> sql: "service account"
sql -> rem: "linked server"
```

## Before you begin

- Use **Windows sign-in** where you can, so no password is stored. If you need a SQL login, keep the password in a secret store. **Never put it in code or in a saved script.**
- Give each app its own account, with only the rights it needs. Never `sa`.
- Install a **trusted certificate** on SQL Server before you update drivers.

## App drivers

| Language | Driver | Example without a password |
|---|---|---|
| .NET | `Microsoft.Data.SqlClient` | `Server=sql01.example.com;Database=CRM;Integrated Security=true` |
| ODBC, and Python with `pyodbc` | ODBC Driver 18 | `Driver={ODBC Driver 18 for SQL Server};Server=sql01.example.com;Database=CRM;Trusted_Connection=yes` |
| Java | `mssql-jdbc` | `jdbc:sqlserver://sql01.example.com:1433;databaseName=CRM;integratedSecurity=true` |

### New drivers encrypt by default

ODBC Driver 18 and `Microsoft.Data.SqlClient` 4.0 and later **turn on encryption and check the certificate**. After an update you can see:

> The certificate chain was issued by an authority that is not trusted.

- **Fix:** give SQL Server a certificate that the clients trust, and connect with the name in that certificate.
- **Don't** make `TrustServerCertificate=yes` your fix. Traffic is still encrypted, but the client no longer checks **which server** it reached.

For an availability group, connect to the **listener** and add `MultiSubnetFailover=True` (`Yes` in ODBC), so the client finds the new primary faster.

## Linked servers

A linked server lets one SQL Server query another:

```sql
EXEC sp_addlinkedserver @server = N'SQL02', @srvproduct = N'SQL Server';

-- each user connects with their own account
EXEC sp_addlinkedsrvlogin @rmtsrvname = N'SQL02', @useself = 'TRUE';

EXEC sp_testlinkedserver N'SQL02';
SELECT TOP (10) * FROM [SQL02].[CRM].[dbo].[Customer];
```

- With `@useself = 'TRUE'` and Windows users, you need Kerberos delegation. Without it, you get `Login failed for user 'NT AUTHORITY\ANONYMOUS LOGON'`. See [known errors](../troubleshooting/known-issues.md#connection-and-sign-in).
- **Avoid one shared remote login.** Everyone who can use the linked server gets that login's rights.
- Large joins between servers are often slow. Filter on the remote server, or copy the data.

## SSIS, reports and analysis

| Tool | What it does | Notes |
|---|---|---|
| Integration Services (SSIS) | Moves and changes data | Deploy to the SSISDB catalog, and run with SQL Server Agent |
| Reporting Services (SSRS) | Reports | **SQL Server 2025 has no new SSRS.** Its successor is Power BI Report Server |
| Analysis Services (SSAS) | Data models for analysis | Power BI and Excel can connect to it |

## Monitoring

Give the monitoring tool its own login with only this right:

```sql
-- SQL Server 2022 and later
GRANT VIEW SERVER PERFORMANCE STATE TO [EXAMPLE\svc_monitor];

-- SQL Server 2019
GRANT VIEW SERVER STATE TO [EXAMPLE\svc_monitor];
```

Some tools need more, so check their documentation. Don't make them `sysadmin` just to avoid a permission error.

| Look at | Where |
|---|---|
| What sessions wait for | `sys.dm_os_wait_stats` |
| Expensive queries | Query Store, or `sys.dm_exec_query_stats` |
| Performance counters | `sys.dm_os_performance_counters` |

These views start from zero after a restart. Query Store keeps its history.

## Verify

Connect from the app's own server, then run:

```sql
SELECT encrypt_option, auth_scheme, net_transport
FROM sys.dm_exec_connections WHERE session_id = @@SPID;
```

It works as intended when `encrypt_option` is `TRUE` and, for Windows sign-in from another computer, `auth_scheme` is `KERBEROS`.

Nothing here was run on a real SQL Server.

Sources: [ODBC driver changes](https://learn.microsoft.com/en-us/sql/connect/odbc/major-version-differences),
[SqlClient encryption](https://learn.microsoft.com/en-us/sql/connect/ado-net/encryption-and-certificate-validation),
[linked server logins](https://learn.microsoft.com/en-us/sql/relational-databases/system-stored-procedures/sp-addlinkedsrvlogin-transact-sql),
[listeners](https://learn.microsoft.com/en-us/sql/database-engine/availability-groups/windows/listeners-client-connectivity-application-failover),
[new in SQL Server 2025](https://learn.microsoft.com/en-us/sql/sql-server/what-s-new-in-sql-server-2025)

---

## See also

- [SQL Server — How It Works](how-it-works.md)
- [SQL Server — Ports](ports.md)
- [SQL Server — Encryption](../security/encryption.md)
