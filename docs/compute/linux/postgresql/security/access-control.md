---
tags:
  - linux
  - security
description: "PostgreSQL access control: group roles, schema and table rights, default privileges, row-level security, and removing a user safely."
---
# PostgreSQL — Access Control

<div class="kb-summary">
Give people and apps only the rights they need, check who has what, and remove a role safely.

*Applies to: PostgreSQL 15 to 19 on RHEL and Ubuntu LTS*
</div>

```d2
direction: right
a: "Person or app role"
b: "Group role"
c: "Database, schema and tables"
a -> b: "Member of"
b -> c: "Has rights on"
```

!!! note "What was checked"
    The facts come from the [PostgreSQL 19 documentation](https://www.postgresql.org/docs/current/) and the pgBackRest guides. Nothing here was run on a production server. Try commands on a test server first.

## Before you begin

- **Access:** a role that can manage roles and settings
- **Changes:** get approval, and test on another server first. **Keep one `psql` session open** while you change login rules, so you can undo a mistake
- **Names:** replace anything in `<angle brackets>` with your own value

## Create the Roles

Give rights to a **group role**, then add people and apps to it:

```sql
CREATE ROLE app_read NOLOGIN;
CREATE ROLE app_write NOLOGIN;
CREATE ROLE report_user LOGIN;
GRANT app_read TO report_user;
```

Set the password in `psql` with `\password report_user`. If you type it into `CREATE ROLE`, it can end up in the history or the server log.

## Give Rights to One Schema

```sql
GRANT CONNECT ON DATABASE <database> TO app_read, app_write;
GRANT USAGE ON SCHEMA <schema> TO app_read, app_write;
GRANT SELECT ON ALL TABLES IN SCHEMA <schema> TO app_read;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA <schema> TO app_write;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA <schema> TO app_write;
```

`ALL TABLES` only covers tables that exist now. For later ones, name the role that **creates** the tables:

```sql
ALTER DEFAULT PRIVILEGES FOR ROLE <owner_role> IN SCHEMA <schema>
  GRANT SELECT ON TABLES TO app_read;
ALTER DEFAULT PRIVILEGES FOR ROLE <owner_role> IN SCHEMA <schema>
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_write;
```

## Close the Open Defaults

Every role can connect to a new database by default. Grant `CONNECT` to the roles that need it **before** you take it away from everyone:

```sql
REVOKE CONNECT, TEMPORARY ON DATABASE <database> FROM PUBLIC;
```

If the database came from version 14 or earlier, everyone may also be able to create objects in the `public` schema:

```sql
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
```

## Built-in Roles

| Role | What it gives |
|---|---|
| `pg_monitor` | Read monitoring views and settings |
| `pg_read_all_data` | Read **every** table |
| `pg_write_all_data` | Change **every** table |
| `pg_maintain` (17 and later) | Vacuum, analyze and reindex every table |

Use `pg_monitor` for monitoring tools, not a superuser.

## Limit People to Their Own Rows

```sql
ALTER TABLE <table> ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_rows ON <table> USING (owner = current_user);
```

- Without a policy, nobody except the table's owner sees any rows
- Superusers and roles with `BYPASSRLS` always see everything
- The owner does too, unless you add `FORCE ROW LEVEL SECURITY`
- If an app uses one login for everyone, `current_user` is the same for all of them, so this doesn't separate its users

## See Who Has What

```sql
SELECT grantee, table_schema, table_name, privilege_type
FROM information_schema.role_table_grants
WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
ORDER BY 1, 2, 3;

SELECT rolname FROM pg_roles WHERE rolsuper OR rolbypassrls;
```

Also use `\du` for roles, `\l` for databases and `\ddp` for default rights.

## Remove a Role

First stop it from logging in, and wait to see if anything breaks:

```sql
ALTER ROLE <role> NOLOGIN;
```

People who are already connected stay connected. Then move what it owns, **in every database** where it owns something or has rights:

```sql
REASSIGN OWNED BY <role> TO <new_owner>;
```

!!! danger "DROP OWNED deletes objects"
    `DROP OWNED BY <role>` removes the role's rights, but it also **deletes everything the role still owns** in that database. Run it only after `REASSIGN OWNED`, and check that you have a backup.

When it owns nothing and has no rights left, run `DROP ROLE <role>;`.

## Verify

- Log in as the role. It can do its job, and nothing more
- The superuser list only has names you expect

## See also

- [PostgreSQL — Authentication](authentication.md)
- [PostgreSQL — Hardening](hardening.md)
- [Privileges (postgresql.org)](https://www.postgresql.org/docs/current/ddl-priv.html)
