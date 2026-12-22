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

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `xtrabackup: error: Target directory '/backup/xb-2024-04-15' already exists` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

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
