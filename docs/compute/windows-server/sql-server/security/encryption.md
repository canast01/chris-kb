---
tags:
  - windows
  - security
description: "SQL Server encryption: TLS certificates for connections, TDE for databases, encrypted backups, Always Encrypted and key backups."
---
# SQL Server — Encryption

<div class="kb-summary">
Encrypt SQL Server connections, databases and backups, and keep the certificates safe.

*Applies to: SQL Server 2019, 2022 and 2025 on Windows Server*
</div>

```d2
direction: down
a: "Create the certificate"
b: "Back it up, with its private key"
q: "Did a test restore work?" {shape: diamond}
c: "Turn on encryption"
d: "Stop, and fix the backup"
a -> b
b -> q
q -> c: "Yes"
q -> d: "No"
```

!!! note "What was checked"
    The facts come from [Microsoft's SQL Server documentation](https://learn.microsoft.com/en-us/sql/sql-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** `sysadmin`, or `securityadmin` for logins
- **Changes:** get approval, and test on another server first. **Keep one admin session open** until you have tested a new login
- **Names:** replace anything in `<angle brackets>` with your own value

## Encrypt Connections

By default, SQL Server uses a certificate it made itself. Clients can't check who made that, so use one from your CA.

The certificate must:

- be for **server authentication**, and still be valid
- have every name that clients use, including the availability group listener
- be in the **local computer** store, with a private key that the SQL Server service account can read

To set it up:

1. Open **SQL Server Configuration Manager**, then **SQL Server Network Configuration**
2. Right-click **Protocols for** your instance, and choose **Properties**
3. Pick the certificate on the **Certificate** tab
4. Restart SQL Server at an agreed time. **If the service account can't read the key, SQL Server may not start**
5. Test from another computer, without the "trust server certificate" option
6. When every app works, set **Force Encryption** to **Yes** on the **Flags** tab, and restart again

See which connections aren't encrypted:

```sql
SELECT s.login_name, s.host_name, s.program_name, c.encrypt_option
FROM sys.dm_exec_connections AS c
JOIN sys.dm_exec_sessions AS s ON s.session_id = c.session_id
WHERE c.encrypt_option = 'FALSE' AND c.net_transport <> 'Shared memory';
```

**Force Strict Encryption** (2022 and later) is stricter. Older drivers can't connect at all, so test every app first.

Renew the certificate before it expires, on every replica. This needs a restart too.

## Encrypt a Database with TDE

TDE encrypts the database files and their backups. It doesn't hide data from people who can log in.

!!! danger "If you lose the certificate, you lose the backups"
    Without the certificate **and** its private key, you can't restore the database on another server. Keep them for as long as you keep any backup that needs them.

1. See if there's already a master key and a certificate:

    ```sql
    USE master;
    SELECT name FROM sys.symmetric_keys WHERE name = '##MS_DatabaseMasterKey##';
    SELECT name, expiry_date, pvt_key_last_backup_date FROM sys.certificates WHERE name NOT LIKE '##%';
    ```

2. Create what's missing:

    ```sql
    USE master;
    CREATE MASTER KEY ENCRYPTION BY PASSWORD = '<strong_password>';
    CREATE CERTIFICATE <tde_cert> WITH SUBJECT = 'TDE certificate';
    ```

3. Back up the certificate:

    ```sql
    USE master;
    BACKUP CERTIFICATE <tde_cert> TO FILE = '<folder>\<tde_cert>.cer'
      WITH PRIVATE KEY (FILE = '<folder>\<tde_cert>.pvk',
                        ENCRYPTION BY PASSWORD = '<file_password>');
    ```

4. Move both files off this server, and store the password somewhere else. **Load them on a test server to prove they work.** In an availability group, load them on every replica too
5. Only then, turn on encryption:

    ```sql
    USE [<database>];
    CREATE DATABASE ENCRYPTION KEY WITH ALGORITHM = AES_256
      ENCRYPTION BY SERVER CERTIFICATE <tde_cert>;
    ALTER DATABASE [<database>] SET ENCRYPTION ON;
    ```

6. Watch it. State `3` means finished:

    ```sql
    SELECT DB_NAME(database_id) AS db, encryption_state, percent_complete
    FROM sys.dm_database_encryption_keys;
    ```

7. Take a new full backup, and restore it on the test server

The first encryption reads and writes the whole database, so start it at a quiet time. `tempdb` gets encrypted too.

## Load the Certificate on Another Server

The server needs its own master key first:

```sql
USE master;
CREATE CERTIFICATE <tde_cert> FROM FILE = '<folder>\<tde_cert>.cer'
  WITH PRIVATE KEY (FILE = '<folder>\<tde_cert>.pvk',
                    DECRYPTION BY PASSWORD = '<file_password>');
```

## Encrypt a Backup

You can do this without TDE. It needs a certificate too, and the same rule applies: **back up the certificate first**.

```sql
BACKUP DATABASE [<database>] TO DISK = N'<folder>\<database>_enc.bak'
  WITH COMPRESSION, CHECKSUM,
       ENCRYPTION (ALGORITHM = AES_256, SERVER CERTIFICATE = <backup_cert>);
```

## Hide Columns from Administrators

**Always Encrypted** encrypts single columns, such as ID numbers, inside the app. The keys stay with the app, so even `sysadmin` can't read the data. The app's driver must support it, and many kinds of search stop working. Follow [Microsoft's guide](https://learn.microsoft.com/en-us/sql/relational-databases/security/encryption/always-encrypted-database-engine).

## Verify

- `encrypt_option` is `TRUE` for every connection over the network
- `encryption_state` is `3` for each database you encrypted
- A test restore worked with the saved certificate

## See also

- [SQL Server — Authentication](authentication.md)
- [SQL Server — Backup and restore](../operations/backup-restore.md)
- [Certificate requirements (microsoft.com)](https://learn.microsoft.com/en-us/sql/database-engine/configure-windows/certificate-requirements)
