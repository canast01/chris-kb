---
tags:
  - windows
  - security
description: "SQL Server logins: Windows and SQL authentication, service accounts with gMSA, Kerberos and SPNs, password rules and failed logins."
---
# SQL Server — Authentication

<div class="kb-summary">
How SQL Server logins work, how to set up a service account, and how to find out why a login fails.

*Applies to: SQL Server 2019, 2022 and 2025 on Windows Server*
</div>

```d2
direction: down
q: "Is the app or person in AD?" {shape: diamond}
a: "Use a Windows login"
b: "Use a SQL login"
c: "Turn on the password rules"
q -> a: "Yes"
q -> b: "No"
b -> c
```

!!! note "What was checked"
    The facts come from [Microsoft's SQL Server documentation](https://learn.microsoft.com/en-us/sql/sql-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** `sysadmin`, or `securityadmin` for logins
- **Changes:** get approval, and test on another server first. **Keep one admin session open** until you have tested a new login
- **Names:** replace anything in `<angle brackets>` with your own value

## Login Types

| Mode | What it allows |
|---|---|
| Windows Authentication | Windows and AD accounts only. **Use this if you can** |
| Mixed Mode | Windows accounts, plus SQL logins with their own passwords |

There's no mode that allows only SQL logins. See which one you have (`1` means Windows only):

```sql
SELECT SERVERPROPERTY('IsIntegratedSecurityOnly') AS windows_only;
```

Changing the mode needs a restart of SQL Server.

## Create a SQL Login

```sql
CREATE LOGIN [<login>] WITH PASSWORD = '<strong_password>',
  CHECK_POLICY = ON, CHECK_EXPIRATION = OFF;
```

- `CHECK_POLICY` uses the Windows password rules, including lockout
- `CHECK_EXPIRATION` makes the password expire. For an app, that causes an outage unless someone changes it in time
- The password can end up in your query history. Close the window without saving

In an availability group, create the login on every replica **with the same SID**. If you don't, it stops working after a failover.

## Change an App's Password

SQL Server keeps only one password per login. To avoid downtime, make a second login with the same rights, move the app to it, then disable the old one.

## Use a gMSA for the Service

A group Managed Service Account (gMSA) has a password that AD changes by itself. In a domain that has a KDS root key:

```powershell
New-ADServiceAccount -Name "<gmsa>" -DNSHostName "<gmsa>.<domain>" `
  -PrincipalsAllowedToRetrieveManagedPassword "<server>$"
```

Then, on the SQL Server:

```powershell
Install-ADServiceAccount -Identity "<gmsa>"
Test-ADServiceAccount -Identity "<gmsa>"
```

If the test says `True`, set the account in **SQL Server Configuration Manager**, not in Windows Services. Type `<DOMAIN>\<gmsa>$` and leave the password empty. This restarts SQL Server.

## Check Kerberos

```sql
SELECT auth_scheme, net_transport FROM sys.dm_exec_connections WHERE session_id = @@SPID;
```

Run it from another computer. `KERBEROS` is best. `NTLM` usually means that a service name (SPN) is missing or on the wrong account:

```cmd
setspn -L <DOMAIN>\<service_account>
setspn -Q MSSQLSvc/<server_fqdn>:1433
setspn -X
```

These only read. `setspn -X` finds duplicates. To add a missing one, a domain admin uses `setspn -S`, which checks for duplicates first.

## Find Out Why a Login Failed

The person only sees a general message. The real reason is in the error log:

```sql
EXEC sp_readerrorlog 0, 1, N'Login failed';
```

| State | What it means |
|---|---|
| 5 | There's no such login |
| 7 | The login is disabled, and the password is wrong |
| 8 | The password is wrong |
| 11, 12 | The login is valid, but isn't allowed into the server |
| 18 | The password must be changed |
| 38, 46 | The database doesn't exist, or can't be opened |
| 58 | A SQL login was used, but only Windows logins are allowed |

To unlock a SQL login, use `ALTER LOGIN [<login>] WITH PASSWORD = '<new_password>' UNLOCK;`. First find out **what** locked it. It's often an app with an old password.

## Verify

- The right people and apps can log in
- Connections from other computers use `KERBEROS`
- The error log has no failed logins you can't explain

## See also

- [SQL Server — Access control](access-control.md)
- [SQL Server — Encryption](encryption.md)
- [Error 18456 (microsoft.com)](https://learn.microsoft.com/en-us/sql/relational-databases/errors-events/mssqlserver-18456-database-engine-error)
