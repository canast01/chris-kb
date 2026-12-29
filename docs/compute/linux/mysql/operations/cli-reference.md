---
tags:
  - linux
  - operations
description: "MySQL command reference: the mysql client, saved logins, mysqldump, mysqlbinlog, mysqlcheck and Percona Toolkit, with the risk of each."
---
# MySQL — CLI Reference

<div class="kb-summary">
The everyday MySQL commands, how to keep passwords out of them, and which ones can hurt a live database.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
q: "What do you need to do?" {shape: diamond}
a: "mysql"
b: "mysqldump"
c: "XtraBackup"
d: "mysqlbinlog"
q -> a: "Run SQL"
q -> b: "Copy a database"
q -> c: "Copy the server"
q -> d: "Read changes"
```

!!! note "What was checked"
    The facts come from the [MySQL 9.7 manual](https://dev.mysql.com/doc/refman/9.7/en/) and Percona's guides. Nothing here was run on a production server. **MariaDB is a different product now**, and some of these commands don't work there.

## Before you begin

- **Access:** a MySQL account with the rights you need
- **Changes:** most steps only read. Get approval, and agree on a time, before you change anything
- **Names:** replace anything in `<angle brackets>` with your own value

## Log In

Save the login once, so the password isn't in your commands or history:

```bash
mysql_config_editor set --login-path=<name> --host=<host> --user=<user> --password
mysql --login-path=<name>
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

The saved file hides the password from view, but **it isn't strongly protected**. Keep it readable only by you.

Useful commands inside `mysql`:

| Command | What it does |
|---|---|
| `STATUS;` | Show the server, your account and whether TLS is on |
| `SHOW DATABASES;` | List databases |
| `SHOW FULL PROCESSLIST;` | Show who is connected and what they're running |
| `SHOW CREATE TABLE <table>;` | Show how a table was made |
| `SHOW ENGINE INNODB STATUS\G` | Show InnoDB details, including the last deadlock |

End a line with `\G` instead of `;` to see wide rows as a list.

## Copy a Database

```bash
mysqldump --login-path=<name> --single-transaction --routines --events \
  --set-gtid-purged=OFF <database> > <database>.sql
tail -1 <database>.sql
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

The last line should start with `-- Dump completed`. If it doesn't, the dump isn't complete.

- `--single-transaction` lets people keep working, but only protects InnoDB tables. Don't change table structures while it runs
- The file holds real data, so protect it

**Load it into a new, empty database:**

```bash
mysql --login-path=<name> -e "CREATE DATABASE <new_database>"
mysql --login-path=<name> <new_database> < <database>.sql
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

!!! danger "A dump replaces tables"
    By default, a dump drops each table and makes it again. If you load it into the live database, **you lose the current data**. If a load stops with an error, don't use `--force`. Find the cause and start again in a new database.

## Read the Binary Log

```bash
mysqlbinlog --login-path=<name> --read-from-remote-server \
  --base64-output=DECODE-ROWS --verbose <binlog_file> | less
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

This only shows the changes. **Don't pipe it into a live server.** See [Go back to a point in time](backup-restore.md#go-back-to-a-point-in-time).

## Other Tools

| Command | What it does | Risk |
|---|---|---|
| `mysqladmin ping` | Checks that the server answers | None |
| `mysqlcheck --check <db>` | Checks tables | Adds load, and can hold up changes |
| `mysqlcheck --optimize <db>` | Rebuilds tables | Adds heavy disk load and needs free space |
| `pt-query-digest <slow_log>` | Sums up slow queries | None. Run it on another server |
| `pt-online-schema-change` | Changes a big table while people work | **Changes data.** Test it first |
| `pt-kill` | Ends sessions that match a rule | **Can end real work** |

`mysqlcheck --repair` doesn't work on InnoDB tables.

## Verify

- `STATUS;` shows the server and account you expected
- A copied database has the tables and row counts you expected
- The error log has no new errors

## See also

- [MySQL — Procedures](procedures.md)
- [MySQL — Backup and restore](backup-restore.md)
- [MySQL — Install and upgrade](install-upgrade.md)
