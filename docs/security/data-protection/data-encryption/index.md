---
tags:
  - security
description: "Check whether disks, network traffic and SQL Server databases are encrypted, and keep the keys safe."
---
# Data Protection — Data Encryption

<div class="kb-summary">
Is the data encrypted, and can you still open it if a server is lost?

*Applies to: Linux LUKS, TLS on nginx, SQL Server TDE*
</div>

```d2
direction: right

d: "Data"
r: "At rest:\ndisk or database"
t: "In transit:\nTLS"
k: "Key or certificate"
b: "Backup of the key,\nkept somewhere else"

d -> r
d -> t
r -> k: needs
t -> k: needs
k -> b: copy
```

**The main rule:** encrypted data is only as safe as its key. If you lose the key, you lose the data. A backup of the data doesn't help without the key.

## Before you begin

- You need root on Linux, or a database admin account on SQL Server
- The checks here only read. Backing up a header or a key makes a **secret file**, so decide first where to keep it
- Turning on encryption is a change. Plan it, get approval, and test it on a test system

## Linux disks (LUKS)

These commands only read:

```bash
# Is this disk encrypted?
cryptsetup isLuks /dev/sdb && echo "LUKS" || echo "Not LUKS, or no permission: run as root"

# Which encrypted disks are open now?
dmsetup ls --target crypt

# Show the header: version, cipher and key slots
cryptsetup luksDump /dev/sdb
```

**Back up the header.** If the header is damaged, [all data is lost for good unless you have a header backup](https://gitlab.com/cryptsetup/cryptsetup/-/blob/main/man/cryptsetup.8.adoc).

```bash
# Writes a copy of the header to a file. It doesn't change the disk
cryptsetup luksHeaderBackup /dev/sdb --header-backup-file /secure/sdb-luks-header.img
```

- Keep the file somewhere safe, **not on the same server**
- Treat it as a secret. It opens the disk with any passphrase that was valid when you made the copy, [even if you removed that passphrase later](https://gitlab.com/cryptsetup/cryptsetup/-/blob/main/man/cryptsetup-luksHeaderBackup.8.adoc)
- Make a new copy after you change a passphrase, and destroy the old copy

## Network traffic (TLS)

Allow only TLS 1.2 and 1.3. In nginx:

```nginx
ssl_protocols TLSv1.2 TLSv1.3;
```

For the list of ciphers, use the [Mozilla generator](https://ssl-config.mozilla.org/) instead of an old list from a web page. Test the file before you reload:

```bash
nginx -t
```

Check from another computer. The first command must fail, and the second must work:

```bash
openssl s_client -connect app.example.com:443 -servername app.example.com -tls1_1 </dev/null
openssl s_client -connect app.example.com:443 -servername app.example.com -tls1_2 </dev/null
```

The first test can also fail because your own `openssl` no longer supports TLS 1.1. The [TLS page](../../../networking/protocols/tls/index.md) explains more.

## SQL Server databases (TDE)

!!! danger "Back up the certificate AND its private key first"
    TDE encrypts the database files. To open the database on another server, you need [both the certificate and its private key](https://learn.microsoft.com/sql/relational-databases/security/encryption/transparent-data-encryption). **Without them, you can't open the database or restore its backup.**

This only reads. It shows when the private key was last backed up:

```sql
USE master;
SELECT pvt_key_last_backup_date,
       DB_NAME(dek.database_id) AS encrypted_database,
       c.name AS certificate_name
FROM sys.certificates AS c
INNER JOIN sys.dm_database_encryption_keys AS dek
        ON c.thumbprint = dek.encryptor_thumbprint;
```

| Result | What it means |
|---|---|
| `NULL` | The key was **never backed up from this server**. Call the database team now, even if the database works |
| A date | A backup was made. It doesn't prove that you still have the files, or that they work |
| No rows | This doesn't prove that encryption is off. Ask the database team |

**If the certificate may be missing:** don't delete, replace or rename a certificate or key. Don't turn encryption off. Don't restart, stop, detach or move the database. Call Microsoft support.

**Before you turn on TDE:**

1. Check the SQL Server version and edition, the backups, the free space and any availability group with the owner. Get approval.
2. Let the database team create the master key and the certificate. If one already exists, **don't replace it**. Find out what uses it.
3. Back up the certificate and its private key. Use a separate password for the key file.
4. **Stop here and test.** Restore a database backup on a test server with copies of those files.
5. Now turn on encryption. Wait until it finishes. Then make a new backup and test it.
6. Keep the certificate, the key and the password for as long as **any backup** may need them, even after you turn encryption off. An expired certificate still works for TDE.

## Next

- [Key Management](../key-management/index.md): who holds the keys, and how to change them
- [Data Classification](../data-classification/index.md): which data must be encrypted
