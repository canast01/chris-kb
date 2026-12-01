---
tags:
  - security
  - windows
description: "SQL Server encryption — Transparent Data Encryption (TDE), Always Encrypted, column-level encryption, TLS for connections, and backup encryption."
---
# SQL Server — Encryption

<div class="kb-summary">
SQL Server encryption — Transparent Data Encryption (TDE), Always Encrypted, column-level encryption, TLS for connections, and backup encryption.

*Applies to: Windows Server 2019 / 2022*
</div>
![SQL Server — Encryption](../../../../assets/compute-windows-server-sql-server-security-encryption.svg)

## Before you begin

- **Access:** Local Administrator or Domain Admin on target hosts
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Transparent Data Encryption (TDE)

TDE encrypts data and log files at rest. I/O is encrypted/decrypted transparently.

```sql
-- 1. Create a master key only if the database team confirms there isn't one
USE master;
CREATE MASTER KEY ENCRYPTION BY PASSWORD = '<strong-password>';

-- 2. Create certificate
CREATE CERTIFICATE TDE_Cert WITH SUBJECT = 'TDE Certificate';

-- 3. Back up the certificate and private key BEFORE turning on encryption.
-- Copy both files off this server, store the password separately, and test a restore.
BACKUP CERTIFICATE TDE_Cert TO FILE = 'D:\Cert\TDE_Cert.cer'
  WITH PRIVATE KEY (FILE = 'D:\Cert\TDE_Cert.pvk', ENCRYPTION BY PASSWORD = '<strong-password>');
```

**Stop here. Don't run the next block yet.** If the backup failed, or you aren't sure it worked, **don't turn on encryption**. Check that both files are there, and that they and the password are stored securely away from this server. Then use copies of the files and a database backup to test a restore on a separate test server. Get separate approval before you continue.

```sql
-- 4. Create database encryption key
USE app_prod;
CREATE DATABASE ENCRYPTION KEY
  WITH ALGORITHM = AES_256
  ENCRYPTION BY SERVER CERTIFICATE TDE_Cert;

-- 5. Enable TDE
ALTER DATABASE app_prod SET ENCRYPTION ON;

-- 6. Verify
SELECT db_name(database_id), encryption_state, percent_complete
FROM sys.dm_database_encryption_keys;
-- encryption_state: 3 = encrypted
```

**Without the certificate and private key, you can't restore or attach the encrypted database on another server.** Keep them for as long as you keep any backup that needs them.

## Always Encrypted

Column-level encryption where the encryption key never leaves the client. SQL Server only sees ciphertext.

```sql
-- Enabled via SQL Server Management Studio wizard
-- Column Master Key (CMK): stored in Windows Certificate Store or Azure Key Vault
-- Column Encryption Key (CEK): encrypted by CMK; stored in SQL Server
-- Application must use Always Encrypted-enabled driver
```

## TLS for Client Connections

```powershell
# Configure via SQL Server Configuration Manager
# Protocols for MSSQLSERVER → Properties → Certificate → select cert
# Force Encryption = Yes
```

```sql
-- Verify connection is encrypted
SELECT encrypt_option FROM sys.dm_exec_connections WHERE session_id = @@SPID;
```

## Backup Encryption

```sql
BACKUP DATABASE app_prod
  TO DISK = 'D:\Backup\app_prod_enc.bak'
  WITH COMPRESSION,
       ENCRYPTION (ALGORITHM = AES_256, SERVER CERTIFICATE = TDE_Cert);
```

---

## See also

- [Sql Server — Hardening](../hardening/)
- [Sql Server — Authentication](../authentication/)
- [Sql Server — Access Control](../access-control/)
