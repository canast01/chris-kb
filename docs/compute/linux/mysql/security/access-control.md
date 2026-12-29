---
tags:
  - linux
  - security
description: "MySQL access control: accounts and hosts, roles, rights for apps and reports, checking who has what, and removing an account safely."
---
# MySQL — Access Control

<div class="kb-summary">
Give people and apps only the rights they need, check who has what, and remove an account safely.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
direction: right
a: "Account: user and host"
b: "Role"
c: "One database"
a -> b: "Has"
b -> c: "Has rights on"
```

!!! note "What was checked"
    The facts come from the [MySQL 9.7 manual](https://dev.mysql.com/doc/refman/9.7/en/) and Percona's guides. Nothing here was run on a production server. **MariaDB is a different product now**, and some of these commands don't work there.

## Before you begin

- **Access:** a MySQL account that can manage users and settings
- **Changes:** get approval, and test on another server first. **Keep one admin session open** until you have tested a new login
- **Names:** replace anything in `<angle brackets>` with your own value

## How Accounts Work

A MySQL account is a **user and a host** together. `'app'@'10.0.1.5'` only works from that computer. `'app'@'%'` works from anywhere, so avoid `%` when you can.

## Create Roles and Accounts

Give rights to a role, then give the role to people and apps:

```sql
CREATE ROLE 'app_read', 'app_write';
GRANT SELECT ON <database>.* TO 'app_read';
GRANT SELECT, INSERT, UPDATE, DELETE ON <database>.* TO 'app_write';

CREATE USER '<user>'@'10.0.1.%' IDENTIFIED BY RANDOM PASSWORD REQUIRE SSL;
GRANT 'app_write' TO '<user>'@'10.0.1.%';
SET DEFAULT ROLE ALL TO '<user>'@'10.0.1.%';
```

- MySQL makes the password and shows it **once**. Put it straight into your password store
- **Don't forget `SET DEFAULT ROLE`.** Without it, the role isn't active when the user logs in
- You don't need `FLUSH PRIVILEGES` after `GRANT` or `CREATE USER`

## Rights to Be Careful With

| Right | Why |
|---|---|
| `ALL ON *.*` | Full control of the server |
| `GRANT OPTION` | Can pass its rights on to others |
| `FILE` | Can read and write files on the server |
| `PROCESS` | Can see other people's queries, and the data in them |
| `CREATE USER` | Can change other accounts |
| Anything on the `mysql` database | Can lead to full control |

An app needs none of these.

## See Who Has What

```sql
SELECT user, host, account_locked FROM mysql.user ORDER BY user, host;
SHOW GRANTS FOR '<user>'@'<host>' USING 'app_write';
SELECT grantee, privilege_type FROM information_schema.user_privileges
WHERE privilege_type NOT IN ('USAGE') ORDER BY 1, 2;
```

Without `USING`, `SHOW GRANTS` lists the role but not what the role can do.

## Remove an Account

1. Lock it, and wait to see if anything breaks:

    ```sql
    ALTER USER '<user>'@'<host>' ACCOUNT LOCK;
    ```

2. People who are already connected stay connected. Find them in the process list
3. Check whether views, routines or events run as this account:

    ```sql
    SELECT routine_schema AS db, routine_name AS name, 'routine' AS type
    FROM information_schema.routines WHERE definer = '<user>@<host>'
    UNION ALL
    SELECT table_schema, table_name, 'view'
    FROM information_schema.views WHERE definer = '<user>@<host>'
    UNION ALL
    SELECT event_schema, event_name, 'event'
    FROM information_schema.events WHERE definer = '<user>@<host>'
    UNION ALL
    SELECT trigger_schema, trigger_name, 'trigger'
    FROM information_schema.triggers WHERE definer = '<user>@<host>';
    ```

4. If any do, change them first, because they can stop working
5. Then run `DROP USER '<user>'@'<host>';`

## Verify

- Log in as the account. It can do its job, and nothing more
- Only names you expect have rights on the whole server

## See also

- [MySQL — Authentication](authentication.md)
- [MySQL — Hardening](hardening.md)
- [Using roles (mysql.com)](https://dev.mysql.com/doc/refman/9.7/en/roles.html)
