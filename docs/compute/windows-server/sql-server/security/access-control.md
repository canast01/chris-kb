---
tags:
  - windows
  - security
description: "SQL Server access control: logins and users, AD groups, database roles, checking who has what, and removing access safely."
---
# SQL Server — Access Control

<div class="kb-summary">
Give people and apps only the rights they need, check who has what, and remove access safely.

*Applies to: SQL Server 2019, 2022 and 2025 on Windows Server*
</div>

```d2
direction: right
a: "AD group"
b: "Login on the server"
c: "User in the database"
d: "Role"
a -> b
b -> c
c -> d: "Member of"
```

!!! note "What was checked"
    The facts come from [Microsoft's SQL Server documentation](https://learn.microsoft.com/en-us/sql/sql-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** `sysadmin`, or `securityadmin` for logins
- **Changes:** get approval, and test on another server first. **Keep one admin session open** until you have tested a new login
- **Names:** replace anything in `<angle brackets>` with your own value

## Logins and Users

- A **login** gets you into the server
- A **user** gets you into one database, and is linked to a login

Someone usually needs both. The easiest way is to give access to an AD group, then manage people in AD.

## Give Access

```sql
CREATE LOGIN [<DOMAIN>\<group>] FROM WINDOWS;
USE [<database>];
CREATE USER [<DOMAIN>\<group>] FOR LOGIN [<DOMAIN>\<group>];
ALTER ROLE db_datareader ADD MEMBER [<DOMAIN>\<group>];
```

For an app, make a role with exactly what it needs:

```sql
USE [<database>];
CREATE ROLE app_role;
GRANT SELECT, INSERT, UPDATE, DELETE ON SCHEMA::<schema> TO app_role;
GRANT EXECUTE ON SCHEMA::<schema> TO app_role;
ALTER ROLE app_role ADD MEMBER [<app_user>];
```

## Roles to Be Careful With

| Role or right | Why |
|---|---|
| `sysadmin` | Full control of the server. No `DENY` can limit it |
| `securityadmin` | Can give out rights, so treat it like `sysadmin` |
| `CONTROL SERVER` | Almost the same as `sysadmin` |
| `db_owner` | Full control of a database. It can even delete it |
| `db_datareader` | Can read **every** table, including new ones |

An app shouldn't have any of the first four.

`DENY` beats `GRANT`, but not for `sysadmin` or the object's owner. A stored procedure can also still read a table that the user is denied, if both have the same owner.

## See Who Has What

Server roles:

```sql
SELECT r.name AS role_name, m.name AS member_name, m.type_desc, m.is_disabled
FROM sys.server_role_members AS rm
JOIN sys.server_principals AS r ON r.principal_id = rm.role_principal_id
JOIN sys.server_principals AS m ON m.principal_id = rm.member_principal_id
ORDER BY r.name, m.name;
```

Roles in one database:

```sql
USE [<database>];
SELECT r.name AS role_name, m.name AS member_name, m.type_desc
FROM sys.database_role_members AS rm
JOIN sys.database_principals AS r ON r.principal_id = rm.role_principal_id
JOIN sys.database_principals AS m ON m.principal_id = rm.member_principal_id
ORDER BY r.name, m.name;
```

These show AD groups, not the people in them. Check the group's members in AD too. Some rights are given without a role, so also look in `sys.server_permissions` and `sys.database_permissions`.

## Remove Access

1. For a person who has access through a group, remove them from the AD group. They must log in to Windows again before it takes full effect
2. For a login, disable it first, and wait to see if anything breaks:

    ```sql
    ALTER LOGIN [<login>] DISABLE;
    ```

3. Existing sessions stay connected. Find them in `sys.dm_exec_sessions`
4. Check that the login doesn't own databases or jobs:

    ```sql
    SELECT name FROM sys.databases WHERE owner_sid = SUSER_SID(N'<login>');
    SELECT name FROM msdb.dbo.sysjobs WHERE owner_sid = SUSER_SID(N'<login>');
    ```

5. Remove the user from each database, then remove the login. Removing the login alone leaves the users behind

## Fix a User after a Restore

After you restore a database on another server, a SQL login may not work, because its ID is different there:

```sql
USE [<database>];
ALTER USER [<user>] WITH LOGIN = [<login>];
```

## Verify

- Log in as the account. It can do its job, and nothing more
- Only names you expect are in `sysadmin`

## See also

- [SQL Server — Authentication](authentication.md)
- [SQL Server — Hardening](hardening.md)
- [Database roles (microsoft.com)](https://learn.microsoft.com/en-us/sql/relational-databases/security/authentication-access/database-level-roles)
