---
tags:
  - linux
  - security
description: "Harden PostgreSQL: limit network access, superusers and login rules, turn on logging, protect files, and stay up to date."
---
# PostgreSQL — Hardening

<div class="kb-summary">
Close the common gaps in a PostgreSQL server without locking out the people and apps that need it.

*Applies to: PostgreSQL 15 to 19 on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
a: "Install the latest minor update"
b: "Limit who can reach the server"
c: "Tighten the login rules"
d: "Limit superusers"
e: "Turn on logging"
f: "Test every app"
a -> b
b -> c
c -> d
d -> e
e -> f
```

!!! note "What was checked"
    The facts come from the [PostgreSQL 19 documentation](https://www.postgresql.org/docs/current/) and the pgBackRest guides. Nothing here was run on a production server. Try commands on a test server first.

## Before you begin

- **Access:** a role that can manage roles and settings
- **Changes:** get approval, and test on another server first. **Keep one `psql` session open** while you change login rules, so you can undo a mistake
- **Names:** replace anything in `<angle brackets>` with your own value

!!! danger "An older version of this page could lock you out"
    It put a rule that rejects everyone **above** the rule that lets the app in. PostgreSQL uses the first match, so the app was blocked. **Don't use saved copies.**

## Limit Network Access

- Set `listen_addresses` to the addresses that apps use. This needs a restart
- Allow port 5432 in the firewall only from the app servers, replicas and admin computers
- Never make the port reachable from the internet

## Tighten the Login Rules

```text
# TYPE   DATABASE     USER                ADDRESS        METHOD
local    all          postgres                           peer
hostssl  <database>   <app_role>          10.0.1.0/24    scram-sha-256
hostssl  replication  <replication_role>  10.0.1.20/32   scram-sha-256
```

- With these rules, `postgres` can only log in on the server itself
- Anything that doesn't match is refused, so you don't need a reject rule
- Look for rules that are too open:

```sql
SELECT line_number, type, database, user_name, address, auth_method
FROM pg_hba_file_rules
WHERE auth_method IN ('trust', 'password', 'md5', 'ident')
   OR address IN ('0.0.0.0', '::', 'all');
```

Then follow [Change the rules safely](authentication.md#change-the-rules-safely).

## Limit Superusers

```sql
SELECT rolname, rolsuper, rolcreaterole, rolreplication, rolbypassrls
FROM pg_roles
WHERE rolsuper OR rolcreaterole OR rolreplication OR rolbypassrls;
```

Apps, backups and monitoring don't need a superuser. A superuser can read every table and **run commands on the server**.

The roles `pg_execute_server_program`, `pg_read_server_files` and `pg_write_server_files` are almost as powerful. Check who has them.

## Turn On Logging

```ini
log_connections = on
log_disconnections = on
log_statement = 'ddl'
log_min_duration_statement = 2000
log_line_prefix = '%m [%p] user=%u,db=%d,app=%a,client=%h '
```

- `ddl` logs changes to tables and roles. The log can then hold sensitive text, so limit who can read it
- `log_min_duration_statement` logs queries that take longer than 2 seconds, with their values
- Send the logs to another server, so an attacker can't delete them

## Protect the Files

```bash
sudo -u postgres stat -c '%a %U %n' <data_folder>
```

```text title="Expected output"
700 postgres /var/lib/pgsql/18/data
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

`750` is also fine, if the server was set up for group access. On Ubuntu, the settings files are in `/etc/postgresql/<version>/main`.

## Remove What You Don't Need

```sql
SELECT extname, extversion FROM pg_extension ORDER BY 1;
```

Pay attention to `file_fdw`, `dblink`, `postgres_fdw` and languages that end in `u`, such as `plpython3u`. They can reach files or other servers. **Ask the owner before you remove one**, because an app may use it.

## Stay Up to Date

Install minor updates soon after they come out, because they include security fixes. Each major version gets them for 5 years. See [Install and upgrade](../operations/install-upgrade.md).

The [CIS PostgreSQL Benchmarks](https://www.cisecurity.org/benchmark/postgresql) have a longer list. Use the one for your version.

## Verify

- Every app, replica and backup still works
- `postgres` can't log in from another computer
- A test login shows up in the log

## See also

- [PostgreSQL — Authentication](authentication.md)
- [PostgreSQL — Access control](access-control.md)
- [PostgreSQL — Encryption](encryption.md)
