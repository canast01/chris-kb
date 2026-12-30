---
tags:
  - jira
  - security
  - encryption
  - tls
description: "Protect Jira data on the way and on disk: HTTPS proxy, certificates for LDAP and mail, database TLS, passwords in files and attachments."
---
# Jira — Encryption

<div class="kb-summary">
Protect Jira data on the network, in the database, in files and in backups.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
u: "People"
p: "Proxy"
j: "Jira"
d: "Database"
l: "Directory, mail"
b: "Encrypted disks\nand backups"
u -> p: "HTTPS"
p -> j
j -> d: "TLS"
j -> l: "TLS"
j -> b
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** root on the proxy and the nodes, admin on the database
- **Changes:** some steps need a restart of Jira. Wrong certificates stop the connection
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

## HTTPS for People

Put a proxy or load balancer in front. Example for nginx:

```nginx
server {
    listen 80;
    server_name jira.example.com;
    return 301 https://jira.example.com$request_uri;
}
server {
    listen 443 ssl;
    server_name jira.example.com;

    ssl_certificate     /etc/ssl/certs/jira.example.com.crt;    # with the chain
    ssl_certificate_key /etc/ssl/private/jira.example.com.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    add_header Strict-Transport-Security "max-age=86400" always;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_set_header Upgrade $http_upgrade;          # WebSockets
        proxy_set_header Connection $connection_upgrade;
        proxy_read_timeout 300s;
        client_max_body_size 100m;                       # not smaller than Jira's attachment limit
    }
}
```

This goes in the `http` part:

```nginx
map $http_upgrade $connection_upgrade { default upgrade; '' close; }
```

```bash
sudo nginx -t && sudo systemctl reload nginx
```

Then set `proxyName`, `proxyPort`, `scheme` and `secure` in Jira. See [Deployment](../../deploy/index.md#4-add-https). If the proxy runs on **another** server, the part to Jira has no protection. Use TLS there too.

!!! warning "Strict-Transport-Security is hard to undo"
    Browsers then refuse HTTP for the time you set. Start with one day. Don't add `includeSubDomains` or `preload` before **all** your sites use HTTPS.

## Certificates That Jira Must Trust

If the directory, mail server or database uses a certificate from your own authority, Jira says `PKIX path building failed`.

1. Get the certificate of the **authority** from the team that runs it. Don't just take it from the connection: that could be the attacker's
2. Compare the fingerprint with them
3. Find the Java that Jira uses: **System > System info**
4. Add it on **every** node. `keytool` asks for the store's password:

```bash
sudo cp <java_home>/lib/security/cacerts <java_home>/lib/security/cacerts.before
sudo <java_home>/bin/keytool -importcert -alias <company_ca> -file <ca.crt> -keystore <java_home>/lib/security/cacerts
```

5. Restart the node

!!! warning "An upgrade removes it"
    Each new Jira brings its own Java. Add this step to your [upgrade plan](../../operations/install-upgrade/index.md). If the alias already exists, don't delete it. Find out what it is.

## Database

- **PostgreSQL:** add `?sslmode=verify-full` to the address in `dbconfig.xml`, and give Jira the authority's certificate. `require` encrypts, but doesn't check who answers
- **SQL Server:** `encrypt=true;trustServerCertificate=false`. From Jira 12.0, the name in the certificate must match. Test it before the upgrade
- **On disk:** encrypt the disk of the database server, or use the database's own encryption (TDE)

!!! danger "SQL Server TDE: save the certificate and its private key first"
    Without them, you can't open the database or **any backup** on another server. Save both outside the server, and test a restore. See [Microsoft's guide](https://learn.microsoft.com/en-us/sql/relational-databases/security/encryption/transparent-data-encryption).

## Passwords in Files

From Jira **10.2**, Jira encrypts the database password in `dbconfig.xml` by itself. The key is on the same server, so this helps only if someone gets the file **without** the key.

- `dbconfig.xml` and the key files: readable only for the `jira` user
- For more safety, keep the password in **HashiCorp Vault** or **AWS Secrets Manager**. See [Atlassian's guide](https://confluence.atlassian.com/adminjiraserver/encrypting-database-password-974378811.html)
- Before you copy such files into a ticket, remove the secrets

## Attachments and Backups

| Where | How |
|---|---|
| Shared home | Encrypt the disk or the file server |
| NFS | The network must be closed, or use Kerberos (`krb5p`) |
| Amazon S3 | Jira reads `filestore-config.xml` in the **local** home. S3 encrypts new files by itself. Block public access |
| Backups | Encrypt them, and keep the key in another place |

The old page showed settings such as `jira.s3.bucket`. They don't exist.

## Mail

**System > Outgoing Mail:** choose **SMTPS** (465), or tick **TLS** (587).

## Verify

```bash
curl -sI http://jira.example.com | grep -i location                       # goes to https
openssl s_client -connect jira.example.com:443 -servername jira.example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -enddate
curl -sv --tlsv1.1 --tls-max 1.1 https://jira.example.com/ 2>&1 | grep -i 'alert\|error'   # must fail
sudo ls -l /var/atlassian/application-data/jira/dbconfig.xml
```

- **PostgreSQL:** `SELECT ssl, count(*) FROM pg_stat_ssl JOIN pg_stat_activity USING (pid) WHERE datname = 'jiradb' GROUP BY ssl;` shows only `t`
- Send a test mail, and sync the directory

## See also

- [Hardening](../hardening/index.md)
- [Ports](../../architecture/ports.md)
- [Authentication](../authentication/index.md)
