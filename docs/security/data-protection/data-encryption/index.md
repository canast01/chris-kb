---
tags:
  - security
---
# Data Protection — Data Encryption

```bash
# Check if encrypted
cryptsetup isLuks /dev/sdb && echo "LUKS" || echo "Not encrypted"

# List open encrypted volumes
dmsetup ls --target crypt

# Dump LUKS header info
cryptsetup luksDump /dev/sdb
```

```nginx
ssl_protocols TLSv1.2 TLSv1.3;
ssl_prefer_server_ciphers on;
ssl_ciphers 'ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384';
```

!!! danger "Database encryption commands removed"
    The old block turned on encryption **without first backing up the certificate and private key**. If the certificate isn't available, or you move or restore the database on another server, [Microsoft's TDE guide](https://learn.microsoft.com/sql/relational-databases/security/encryption/transparent-data-encryption) says you need backups of **both the certificate and its private key**. **Without them, you can't open the database.** Microsoft also says never to drop the certificate that protects the encryption key, and to keep it even after turning encryption off. An expired certificate still works for this type of encryption. **If encryption may be on, contact the database and backup teams straight away, even if the database works.** Check that the exact certificate and private key are backed up in approved secure storage, **away from the server and database backups**. Keep the password for the private key file separate and secure. **Don't delete, replace or rename a certificate or key, turn encryption off, or restart, stop, detach or move the database to fix this.** If the certificate may be missing, contact Microsoft support immediately. Don't overwrite any copies. If the database won't open or data may be lost, treat it as an emergency. The recovery details come from Microsoft. The rest is general safety guidance.

```sql
-- View only: check when the certificate's private key was last backed up
USE master;
SELECT pvt_key_last_backup_date,
       DB_NAME(dek.database_id) AS encrypted_database,
       c.name AS certificate_name
FROM sys.certificates AS c
INNER JOIN sys.dm_database_encryption_keys AS dek
        ON c.thumbprint = dek.encryptor_thumbprint;
```

**`NULL` means the private key hasn't been backed up from this server. Get help straight away.** A blank result doesn't prove that encryption is off. An old date may not match the copies you have. **A date doesn't prove that the files work or that you can restore the database.**

**Before turning on encryption:**

1. Check the exact database, SQL Server version and edition, backups, free space, availability groups and recovery plan with its owner. Get approval.
2. Have the database team create the master key and certificate. Use unique passwords from approved secure storage, **never from this page**. **If a master key or certificate already exists, don't replace it.** Find out what uses it.
3. Back up the certificate **and its private key**. Use a separate password for the private key file. Keep copies and that password in approved secure storage, away from the server and database backups.
4. **Stop.** Check that both backup commands finished and both files are there. Use copies of the files and a database backup to test a restore on a separate test server.
5. Get separate approval to turn on encryption. Check its progress until it finishes, then make and test a new database backup.
6. Keep the right certificate, private key and password for as long as **any backup** may need them.


```d2
direction: down

component_a: "Component A" {shape: rectangle}
component_b: "Component B" {shape: rectangle}
component_c: "Component C" {shape: rectangle}

component_a -> component_b: uses
component_b -> component_c: uses
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

