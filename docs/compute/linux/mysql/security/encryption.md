---
tags:
  - linux
  - security
description: "MySQL encryption — InnoDB tablespace encryption (TDE), SSL/TLS for connections, encrypted backups, and keyring plugin configuration."
---
# MySQL / MariaDB — Encryption

<div class="kb-summary">
MySQL encryption — InnoDB tablespace encryption (TDE), SSL/TLS for connections, encrypted backups, and keyring plugin configuration.

*Applies to: RHEL / Ubuntu LTS*
</div>
![MySQL / MariaDB — Encryption](../../../../assets/compute-linux-mysql-security-encryption.svg)

## Before you begin

- **Access:** root or sudo-capable account on target hosts
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## InnoDB Tablespace Encryption (TDE)

Requires a keyring component. MySQL 8.4 removed the `keyring_file` plugin, so use `component_keyring_file`. Back up the keyring separately: without it, encrypted tables can't be read. Follow [the component setup guide](https://dev.mysql.com/doc/refman/8.4/en/keyring-file-component.html), including when moving keys from the old plugin.

```sql
-- Enable encryption for a table
CREATE TABLE sensitive (id INT, data VARCHAR(255)) ENCRYPTION='Y';

-- Encrypt an existing table
ALTER TABLE users ENCRYPTION='Y';

-- Check which tables are encrypted
SELECT TABLE_SCHEMA, TABLE_NAME, CREATE_OPTIONS
FROM information_schema.TABLES
WHERE CREATE_OPTIONS LIKE '%ENCRYPTION%';

-- Enable default encryption for all new InnoDB tables
SET GLOBAL default_table_encryption = ON;
```

## SSL/TLS for Client Connections

```bash
# MySQL creates missing certificates at startup by default (mysql_ssl_rsa_setup was removed in 8.4)
# Confirm this connection is encrypted: the value must not be empty
mysql -h 127.0.0.1 -u root -p -e "SHOW SESSION STATUS LIKE 'Ssl_cipher';"
```

```sql
-- Confirm active connection uses SSL
STATUS;   -- look for "SSL: Cipher in use is ..."

-- Require SSL for all connections from a specific user
ALTER USER 'appuser'@'%' REQUIRE SSL;
```

## Binlog Encryption

```ini
[mysqld]
binlog_encryption = ON    # MySQL 8.0.14+
```

## Backup Encryption

```bash
# Percona XtraBackup with AES256
xtrabackup --backup --encrypt=AES256 \
  --encrypt-key-file=/etc/xtrabackup.key \
  --target-dir=/backup/xb-$(date +%F)
```


```text title="Expected output"
xtrabackup: recognized server arguments: --datadir=/var/lib/mysql --port=3306
xtrabackup: recognized client arguments: --socket=/var/run/mysqld/mysqld.sock
230415 14:32:18 Backup created in directory '/backup/xb-2024-04-15'
230415 14:32:18 MySQL binlog position: filename 'mysql-bin.000042', position '1847293'
230415 14:32:45 [00] Encrypting backup with AES256...
230415 14:32:52 [00] Encryption completed
230415 14:32:52 Backup successfully prepared
230415 14:32:53 All done! Backup saved in '/backup/xb-2024-04-15'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `xtrabackup: error: failed to read encryption key from '/etc/xtrabackup.key': Permission denied` | Ensure the key file is readable by the MySQL/backup user with `chmod 400 /etc/xtrabackup.key && chown mysql:mysql /etc/xtrabackup.key`. |
    | `xtrabackup: error: Target directory '/backup/xb-2024-04-15' already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `xtrabackup: error: Failed to connect to MySQL server on 'localhost' (111)` | Verify MySQL is running with `systemctl status mysql` and check socket/port connectivity. |
## Key Rotation

```sql
-- Rotate the master key (re-encrypts all tablespace keys)
ALTER INSTANCE ROTATE INNODB MASTER KEY;
```

---

## See also

- [Mysql — Hardening](../hardening/)
- [Mysql — Authentication](../authentication/)
- [Mysql — Access Control](../access-control/)
