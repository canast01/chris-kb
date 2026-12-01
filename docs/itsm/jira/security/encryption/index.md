---
tags:
  - jira
  - security
---
# Jira — Encryption

```nginx
# /etc/nginx/sites-available/jira
server {
    listen 80;
    server_name jira.corp.example.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name jira.corp.example.com;

    ssl_certificate     /etc/ssl/certs/jira.corp.example.com.crt;
    ssl_certificate_key /etc/ssl/private/jira.corp.example.com.key;

    # TLS hardening
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers 'ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305';
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:20m;
    ssl_session_timeout 10m;
    ssl_session_tickets off;

    # HSTS
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
    add_header X-Content-Type-Options nosniff always;
    add_header X-Frame-Options SAMEORIGIN always;
    add_header Referrer-Policy strict-origin-when-cross-origin always;

    # Proxy to Jira
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_read_timeout 300s;
        client_max_body_size 100m;  # Match Jira attachment limit
    }
}
```

```bash
# Import LDAP CA certificate into Jira's JVM truststore
$JAVA_HOME/bin/keytool -import \
  -alias corp-ldap-ca \
  -file /etc/ssl/certs/corp-ca.crt \
  -keystore $JAVA_HOME/lib/security/cacerts \
  -storepass changeit \
  -noprompt

# Verify the certificate was imported
$JAVA_HOME/bin/keytool -list \
  -keystore $JAVA_HOME/lib/security/cacerts \
  -storepass changeit | grep corp-ldap-ca

# Test LDAPS connectivity
ldapsearch -H ldaps://dc.corp.example.com:636 \
  -D "CN=jira-svc,OU=ServiceAccounts,DC=corp,DC=example,DC=com" \
  -W \
  -b "DC=corp,DC=example,DC=com" \
  "(sAMAccountName=testuser)" cn mail
```
```sql
-- Enable pgcrypto extension
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Example: Encrypt a custom field column
-- Note: Jira stores data in genericvalue/propertyentry tables
-- Column-level encryption typically applied to sensitive custom field tables

-- Verify encrypted tablespace (Linux dm-crypt/LUKS)
-- The database data directory should reside on an encrypted volume
```
```bash
# Verify PostgreSQL data directory is on encrypted volume
df /var/lib/postgresql/14/main
lsblk -o NAME,FSTYPE,MOUNTPOINT,SIZE | grep dm-

# Check LUKS status
cryptsetup status /dev/mapper/pgdata
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

!!! danger "Database encryption commands removed"
    The old block used a **fixed public password** and turned on encryption **without backing up the certificate or private key**. If the certificate isn't available, or you move or restore the database on another server, [Microsoft's TDE guide](https://learn.microsoft.com/sql/relational-databases/security/encryption/transparent-data-encryption) says you need backups of **both the certificate and its private key**. **Without them, you can't open the database.** Microsoft also says never to drop the certificate that protects the encryption key, and to keep it even after turning encryption off. An expired certificate still works for this type of encryption. **If encryption may be on, contact the database and backup teams straight away, even if the database works.** Check that the exact certificate and private key are backed up in approved secure storage, **away from the server and database backups**. Keep the password for the private key file separate and secure. **Don't delete, replace or rename a certificate or key, turn encryption off, or restart, stop, detach or move the database to fix this.** If the certificate may be missing, contact Microsoft support immediately. Don't overwrite any copies. If the database won't open or data may be lost, treat it as an emergency. The recovery details come from Microsoft. The rest is general safety guidance. **If the password may have been used, let the security team lead.** Don't include it in messages, and keep every password a backup may need.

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

```bash
# Check current attachment home
grep "attachments" /var/atlassian/application-data/jira/dbconfig.xml

# Verify attachment directory is on encrypted volume
df /var/atlassian/application-data/jira/data/attachments/
lsblk -o NAME,FSTYPE,MOUNTPOINT | grep $(df /var/atlassian/application-data/jira/ | awk 'NR==2{print $1}')

# Set correct permissions on attachment directory
chown -R jira:jira /var/atlassian/application-data/jira/data/attachments/
chmod 750 /var/atlassian/application-data/jira/data/attachments/
```
```properties
# jira-config.properties — S3 attachment storage
jira.attachment.storage.type=s3
jira.s3.bucket=jira-attachments-prod
jira.s3.region=eu-west-1
# Use IAM role — no access keys in config
```
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyUnencryptedObjectUploads",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::jira-attachments-prod/*",
      "Condition": {
        "StringNotEquals": {
          "s3:x-amz-server-side-encryption": "aws:kms"
        }
      }
    },
    {
      "Sid": "DenyNonTLSRequests",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::jira-attachments-prod",
        "arn:aws:s3:::jira-attachments-prod/*"
      ],
      "Condition": {
        "Bool": {"aws:SecureTransport": "false"}
      }
    }
  ]
}
```
```properties
# jira-config.properties — SMTP with TLS
jira.mail.smtp.host=mail.corp.example.com
jira.mail.smtp.port=587
jira.mail.smtp.ssl=false
jira.mail.smtp.starttls=true
jira.mail.smtp.auth=true
```

```d2
direction: down

network_controls: "Network Controls" {shape: rectangle}
os_hardening: "OS Hardening" {shape: rectangle}
application_security: "Application Security" {shape: rectangle}
audit_monitoring: "Audit & Monitoring" {shape: rectangle}

network_controls -> os_hardening: hardens
os_hardening -> application_security: hardens
application_security -> audit_monitoring: hardens
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [Jira — Hardening](../hardening/)
- [Jira — Authentication](../authentication/)
- [Jira — Access Control](../access-control/)
