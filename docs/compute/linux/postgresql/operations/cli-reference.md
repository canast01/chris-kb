---
tags:
  - linux
  - operations
description: "PostgreSQL command reference: psql, pg_dump, pg_restore, pg_basebackup, vacuumdb and reindexdb, with the risk of each one."
---
# PostgreSQL — CLI Reference

<div class="kb-summary">
The everyday PostgreSQL commands, what each one does, and which ones can hurt a live database.

*Applies to: PostgreSQL 15 to 19 on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
q: "What do you need to do?" {shape: diamond}
a: "psql"
b: "pg_dump and pg_restore"
c: "pg_basebackup"
d: "vacuumdb and reindexdb"
q -> a: "Run SQL"
q -> b: "Copy one database"
q -> c: "Copy the whole server"
q -> d: "Maintain tables"
```

!!! note "What was checked"
    The facts come from the [PostgreSQL 19 documentation](https://www.postgresql.org/docs/current/) and the pgBackRest guides. Nothing here was run on a production server. Try commands on a test server first.

## Before you begin

- **Access:** the `postgres` Linux account, or a database role with the rights you need
- **Changes:** most steps only read. Get approval, and agree on a time, before you change anything
- **Names:** replace anything in `<angle brackets>` with your own value

## Connect with psql

```bash
sudo -u postgres psql
psql -h <host> -U <user> -d <database>
psql -h <host> -U <user> -d <database> -c "SELECT version();"
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Don't put a password in the command. `psql` asks for it, or reads it from a `~/.pgpass` file that only you can read (`chmod 600`).

| Inside psql | What it does |
|---|---|
| `\l` | List databases |
| `\c <db>` | Connect to another database |
| `\dt` | List tables |
| `\d <table>` | Describe a table |
| `\du` | List roles |
| `\password <role>` | Change a password without showing it in the history or the server log |
| `\i <file.sql>` | Run a SQL file |
| `\timing` | Show how long each query takes |
| `\x` | Show wide rows as a list |
| `\q` | Quit |

## Copy One Database

```bash
pg_dump -U <user> -Fc -f <database>.dump <database>
pg_restore --list <database>.dump
createdb -U <user> <new_database>
pg_restore -U <user> -d <new_database> -j 4 <database>.dump
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

- `pg_dump` doesn't stop people from reading or writing
- **Restore into a new, empty database.** Then check it before anyone uses it
- `pg_dump` leaves out roles. Save them with `pg_dumpall --globals-only`. That file holds password hashes, so protect it

!!! danger "Only restore dumps you trust"
    A restore can run code as the superuser who starts it.

!!! warning "If it says the database already exists"
    **Don't drop the database to clear the error.** It may be live. Use a new name.

## Copy the Whole Server

```bash
pg_basebackup -h <host> -U <replication_role> -D <empty_folder> -X stream -P
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Add `-R` only when you're building a replica. See [Backup and restore](backup-restore.md).

## Maintain Tables

| Command | What it does | Risk |
|---|---|---|
| `vacuumdb --analyze -d <db>` | Cleans dead rows and updates statistics | Adds disk load |
| `vacuumdb --analyze-only -d <db>` | Updates statistics only | Can change query plans |
| `reindexdb --concurrently -d <db>` | Rebuilds indexes while people work | Needs extra disk space |
| `reindexdb -d <db>` | Rebuilds indexes | **Blocks writes** to each table |
| `vacuumdb --full -d <db>` | Rewrites tables to give disk space back | **Blocks reads and writes** |

## Verify

- `SELECT version();` shows the server and version you expected
- A restored database has the tables and row counts you expected
- The server log has no new errors

## See also

- [PostgreSQL — Procedures](procedures.md)
- [PostgreSQL — Backup and restore](backup-restore.md)
- [PostgreSQL — Install and upgrade](install-upgrade.md)
