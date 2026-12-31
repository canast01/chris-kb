---
tags:
  - architecture
  - linux
  - postgresql
description: "Connect apps and tools to PostgreSQL: drivers, TLS, PgBouncer, monitoring, logical replication and backup tools."
---
# PostgreSQL — Integrations

<div class="kb-summary">
How apps, connection pools, monitoring, other databases and backup tools connect to PostgreSQL.

*Applies to: PostgreSQL 15 to 19 on Linux*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
app: "Apps"
pool: "PgBouncer"
pg: "PostgreSQL"
mon: "Monitoring"
sub: "Another database"
app -> pool: "port 6432"
pool -> pg: "port 5432"
mon -> pg: "pg_monitor role"
pg -> sub: "logical\nreplication"
```

## Before you begin

- Give each app its own role, with only the rights it needs. Never the `postgres` superuser.
- **Don't put passwords in code or on the command line.** Use a secret store, or `~/.pgpass` with mode `0600`.

## Drivers

| Language | Driver |
|---|---|
| Python | `psycopg` (version 3), or `asyncpg` for async apps |
| Java | PostgreSQL JDBC driver |
| Node.js | `pg` |
| Go | `pgx` |
| .NET | `Npgsql` |

**Set the TLS mode yourself.** The usual default, `prefer`, connects **without** encryption if the server doesn't offer it, and never checks the server's name. For drivers that use `libpq`:

```text
host=db01.example.com dbname=app user=app sslmode=verify-full sslrootcert=/etc/ssl/certs/company-ca.pem
```

Other drivers have their own names for this setting, so check their documentation.

## PgBouncer

PgBouncer shares a few database connections between many clients.

```ini
; /etc/pgbouncer/pgbouncer.ini
[databases]
app = host=127.0.0.1 port=5432 dbname=app

[pgbouncer]
listen_addr = 10.0.0.10
listen_port = 6432
auth_type = scram-sha-256
auth_file = /etc/pgbouncer/userlist.txt
pool_mode = transaction
max_client_conn = 1000
default_pool_size = 20
```

`default_pool_size` counts for **each user and database pair**. Add them all up and stay below `max_connections`.

| Pool mode | A database connection is given back | Know this |
|---|---|---|
| `session` | When the client disconnects | Everything works, but it saves less |
| `transaction` | After each transaction | **Some features break:** `SET`, `LISTEN`, `PREPARE` in SQL, and session advisory locks |

Test the app in `transaction` mode before production.

## Monitoring

```sql
CREATE ROLE monitor LOGIN;
GRANT pg_monitor TO monitor;
```

Set the password with `\password monitor` in `psql`, so it isn't saved in the history or the server log as plain text.

| Tool | How |
|---|---|
| Prometheus | `postgres_exporter`, port 9187 by default. Limit who can reach it |
| pgBadger | Reads the PostgreSQL log files and makes a report |
| `pg_stat_statements` | An extension that shows the most expensive queries. Needs a restart to turn on |

Watch at least: replication delay, disk space of `pg_wal`, failed archiving, connections, long transactions and `age(datfrozenxid)`.

## Logical replication

It copies chosen tables to another PostgreSQL server. The source needs `wal_level = logical`, which needs a **restart**.

```sql
-- on the source
CREATE PUBLICATION app_pub FOR TABLE orders, customers;

-- on the target, where the same tables must already exist
CREATE SUBSCRIPTION app_sub
  CONNECTION 'host=db01.example.com dbname=app user=repl sslmode=verify-full'
  PUBLICATION app_pub;
```

- **New columns and tables aren't copied.** Add a new column on the target first, then on the source.
- `UPDATE` and `DELETE` need a primary key, or another replica identity.
- The `repl` role needs `REPLICATION`, and `SELECT` on the tables for the first copy.
- **If you stop using a target, remove its slot on the source.** Otherwise the log grows until the disk is full.
- Sequences have their own limits. Read [the restrictions](https://www.postgresql.org/docs/current/logical-replication-restrictions.html) before you switch an app to the target.

## Backup tools

| Tool | What it does |
|---|---|
| `pg_basebackup` | Copies the whole server. Incremental from version 17 |
| pgBackRest | Full, differential and incremental backups, the WAL archive, and checks |
| Barman | A central server that backs up many PostgreSQL servers |
| `pg_dump` / `pg_restore` | One database. For moving data, or getting one table back |

## Verify

From the app's own server:

```bash
psql "host=db01.example.com dbname=app user=app sslmode=verify-full" \
  -c "SELECT ssl, version, cipher FROM pg_stat_ssl WHERE pid = pg_backend_pid();"
```

It works when `ssl` is `t`. Through PgBouncer, this shows the connection between PgBouncer and PostgreSQL, **not** the app's own.

Nothing here was run on a production server.

Sources: [TLS in libpq](https://www.postgresql.org/docs/current/libpq-ssl.html),
[PgBouncer settings](https://www.pgbouncer.org/config.html),
[PgBouncer pool modes](https://www.pgbouncer.org/features.html),
[monitoring roles](https://www.postgresql.org/docs/current/predefined-roles.html),
[logical replication](https://www.postgresql.org/docs/current/logical-replication.html),
[pg_basebackup](https://www.postgresql.org/docs/current/app-pgbasebackup.html),
[pgBackRest](https://pgbackrest.org/),
[postgres_exporter](https://github.com/prometheus-community/postgres_exporter)

---

## See also

- [PostgreSQL — How It Works](how-it-works.md)
- [PostgreSQL — Design Standards](design-standards.md)
- [PostgreSQL — Authentication](../security/authentication.md)
