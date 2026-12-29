---
tags:
  - linux
  - security
description: "MySQL encryption: require TLS, renew certificates, set up a keyring, encrypt tables and binary logs, and protect backups."
---
# MySQL — Encryption

<div class="kb-summary">
Encrypt MySQL connections, tables and backups, and keep the keys safe.

*Applies to: MySQL 8.4 and 9.7 LTS on RHEL and Ubuntu LTS*
</div>

```d2
direction: right
a: "App"
b: "MySQL"
c: "Encrypted tables"
k: "Keyring"
d: "Encrypted backup"
a -> b: "TLS"
b -> c
k -> b: "Unlocks the tables"
b -> d
```

!!! note "What was checked"
    The facts come from the [MySQL 9.7 manual](https://dev.mysql.com/doc/refman/9.7/en/) and Percona's guides. Nothing here was run on a production server. **MariaDB is a different product now**, and some of these commands don't work there.

## Before you begin

- **Access:** a MySQL account that can manage users and settings
- **Changes:** get approval, and test on another server first. **Keep one admin session open** until you have tested a new login
- **Names:** replace anything in `<angle brackets>` with your own value

## Require TLS

MySQL makes its own certificates the first time it starts, so TLS usually works already. Clients can't check who signed those, so use a certificate from your CA.

1. See which connections aren't encrypted:

    ```sql
    SELECT t.processlist_user, t.processlist_host, s.variable_value AS cipher
    FROM performance_schema.status_by_thread s
    JOIN performance_schema.threads t USING (thread_id)
    WHERE s.variable_name = 'Ssl_cipher' AND s.variable_value = '';
    ```

    Connections made on the server itself, through its socket file, also show up here. That's fine

2. Fix those apps
3. Require TLS for everyone:

    ```sql
    SET PERSIST require_secure_transport = ON;
    ```

Tell clients to use `--ssl-mode=VERIFY_IDENTITY`. The default setting quietly falls back to **no encryption**, and `REQUIRED` doesn't check that it's the right server.

## Install or Renew a Certificate

```ini
[mysqld]
ssl_ca   = ca.pem
ssl_cert = server-cert.pem
ssl_key  = server-key.pem
```

The first time, restart MySQL. To renew, replace the files and load them without a restart:

```sql
ALTER INSTANCE RELOAD TLS;
SHOW STATUS LIKE 'Ssl_server_not_after';
```

Existing connections keep the old certificate until they reconnect.

## Encrypt the Tables

You need a **keyring** first. It holds the key that unlocks the tables.

!!! danger "If you lose the keyring, you lose the data"
    Back it up separately from the database, and test a restore with it. After you change the key, back up the keyring again, and **keep the old copy** for as long as you keep the old backups.

1. Set up a keyring component. Follow MySQL's [keyring guide](https://dev.mysql.com/doc/refman/9.7/en/keyring.html). The old `keyring_file` plugin was removed in 8.4
2. Check that it's working:

    ```sql
    SELECT * FROM performance_schema.keyring_component_status;
    ```

3. Encrypt a table. This rebuilds it, so it needs time and disk space:

    ```sql
    ALTER TABLE <table> ENCRYPTION = 'Y';
    ```

4. Encrypt new tables by default:

    ```sql
    SET PERSIST default_table_encryption = ON;
    ```

`component_keyring_file` keeps the key in a file on the same server, so someone who steals the whole disk gets both. A key server is safer.

See what's encrypted:

```sql
SELECT name, encryption FROM information_schema.innodb_tablespaces ORDER BY 2, 1;
```

## Encrypt the Binary Logs

They hold the same data as your tables:

```sql
SET PERSIST binlog_encryption = ON;
```

This also needs the keyring. Files that already exist stay as they are.

## Change the Key

```sql
ALTER INSTANCE ROTATE INNODB MASTER KEY;
```

This is quick, because it doesn't rewrite the tables. Do it on a schedule, and at once if someone may have copied the key.

## Protect the Backups

- A `mysqldump` file is **plain text**, even if the tables are encrypted. Put it on encrypted storage
- XtraBackup needs the keyring settings when it prepares and restores encrypted tables. See [Percona's guide](https://docs.percona.com/percona-xtrabackup/9.7/encrypted-innodb-tablespace-backups.html)

## Verify

- A client with `--ssl-mode=DISABLED` is refused
- `SHOW SESSION STATUS LIKE 'Ssl_cipher';` isn't empty over the network
- A test restore worked with the saved keyring

## See also

- [MySQL — Authentication](authentication.md)
- [MySQL — Hardening](hardening.md)
- [InnoDB encryption (mysql.com)](https://dev.mysql.com/doc/refman/9.7/en/innodb-data-encryption.html)
