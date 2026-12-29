---
tags:
  - windows
  - security
description: "Harden SQL Server: updates, network access, unused features, sa and sysadmin, guest access, auditing and service accounts."
---
# SQL Server — Hardening

<div class="kb-summary">
Close the common gaps in SQL Server without locking out the people and apps that need it.

*Applies to: SQL Server 2019, 2022 and 2025 on Windows Server*
</div>

```d2
direction: down
a: "Install the latest update"
b: "Limit who can reach the server"
c: "Turn off what nobody uses"
d: "Clean up the logins"
e: "Turn on auditing"
f: "Test every app"
a -> b
b -> c
c -> d
d -> e
e -> f
```

!!! note "What was checked"
    The facts come from [Microsoft's SQL Server documentation](https://learn.microsoft.com/en-us/sql/sql-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** `sysadmin`, or `securityadmin` for logins
- **Changes:** get approval, and test on another server first. **Keep one admin session open** until you have tested a new login
- **Names:** replace anything in `<angle brackets>` with your own value

## Limit Network Access

- Allow the SQL Server port (1433 by default) only from the app servers and admin computers
- Never make SQL Server reachable from the internet
- SQL Server Browser (UDP 1434) helps clients find named instances. If every client uses a fixed port, you can turn it off

## Turn Off Unused Features

See what's on now:

```sql
SELECT name, value_in_use FROM sys.configurations
WHERE name IN ('xp_cmdshell', 'Ole Automation Procedures', 'clr enabled',
               'Ad Hoc Distributed Queries', 'cross db ownership chaining',
               'remote admin connections')
ORDER BY name;
```

`0` means off. Ask the app owners before you turn something off. For example, `xp_cmdshell` lets SQL Server run Windows commands:

```sql
EXEC sp_configure 'show advanced options', 1; RECONFIGURE;
EXEC sp_configure 'xp_cmdshell', 0; RECONFIGURE;
EXEC sp_configure 'show advanced options', 0; RECONFIGURE;
```

Database Mail is fine to leave on if your alerts use it.

## Clean Up the Logins

1. See who is in `sysadmin`. Each one needs a reason:

    ```sql
    SELECT m.name, m.type_desc, m.is_disabled
    FROM sys.server_role_members AS rm
    JOIN sys.server_principals AS r ON r.principal_id = rm.role_principal_id
    JOIN sys.server_principals AS m ON m.principal_id = rm.member_principal_id
    WHERE r.name = 'sysadmin';
    ```

2. Turn off `sa`. **First test that another `sysadmin` login works**, and that no app uses `sa`:

    ```sql
    ALTER LOGIN sa DISABLE;
    ```

3. Look for SQL logins with weak settings:

    ```sql
    SELECT name, is_policy_checked, is_disabled,
           PWDCOMPARE('', password_hash) AS blank_password
    FROM sys.sql_logins;
    ```

## Block Guest Access

Every database has a `guest` user, and you can't delete it. In each **user** database, take away its access:

```sql
USE [<database>];
REVOKE CONNECT FROM GUEST;
```

Don't do this in `master`, `msdb` or `tempdb`.

## Turn On Auditing

This records logins and changes to rights:

```sql
USE master;
CREATE SERVER AUDIT <audit>
  TO FILE (FILEPATH = '<folder>\', MAXSIZE = 100 MB, MAX_ROLLOVER_FILES = 10)
  WITH (ON_FAILURE = CONTINUE);
CREATE SERVER AUDIT SPECIFICATION <audit_spec>
  FOR SERVER AUDIT <audit>
  ADD (FAILED_LOGIN_GROUP),
  ADD (SUCCESSFUL_LOGIN_GROUP),
  ADD (SERVER_ROLE_MEMBER_CHANGE_GROUP),
  ADD (AUDIT_CHANGE_GROUP)
  WITH (STATE = ON);
ALTER SERVER AUDIT <audit> WITH (STATE = ON);
```

- `CONTINUE` keeps SQL Server working if it can't write the audit. `SHUTDOWN` **stops the server** instead
- With 10 files, the oldest is overwritten. Send the files to another system, so an attacker can't delete them

Read it:

```sql
SELECT event_time, action_id, succeeded, server_principal_name, statement
FROM sys.fn_get_audit_file('<folder>\*.sqlaudit', DEFAULT, DEFAULT)
ORDER BY event_time DESC;
```

## Limit the Service Accounts

- Use a separate account for each service. A [gMSA](authentication.md#use-a-gmsa-for-the-service) is best
- The accounts must not be local or domain administrators
- Change them only in SQL Server Configuration Manager, which also sets the file permissions

## Stay Up to Date

Install security updates soon after they come out. **SQL Server 2016 is out of support** unless you pay for extra updates. See [Install and upgrade](../operations/install-upgrade.md).

The [CIS SQL Server Benchmarks](https://www.cisecurity.org/benchmark/microsoft_sql_server) have a longer list. Use the one for your version.

## Verify

- Every app, job and backup still works
- `sa` can't log in, and another admin can
- A failed test login shows up in the audit

## See also

- [SQL Server — Authentication](authentication.md)
- [SQL Server — Access control](access-control.md)
- [Security best practices (microsoft.com)](https://learn.microsoft.com/en-us/sql/relational-databases/security/sql-server-security-best-practices)
