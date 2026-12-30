---
tags:
  - confluence
  - security
  - encryption
  - tls
description: "Protect Confluence data on the way and on disk: HTTPS proxy, certificates for LDAP and mail, database TLS, secrets, attachments and backups."
---
# Confluence — Encryption

<div class="kb-summary">
Protect Confluence data on the network, in the database, in files and in backups.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
u: "People"
p: "Proxy"
c: "Confluence"
d: "Database"
l: "Directory, mail"
b: "Encrypted disks\nand backups"
u -> p: "HTTPS"
p -> c
c -> d: "TLS"
c -> l: "TLS"
c -> b
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** root on the proxy and the nodes, admin on the database
- **Changes:** some steps need a restart. Wrong certificates stop the connection
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

## HTTPS for People

Put a proxy or load balancer in front. Example for nginx:

```nginx
server {
    listen 80;
    server_name confluence.example.com;
    return 301 https://confluence.example.com$request_uri;
}
server {
    listen 443 ssl;
    server_name confluence.example.com;

    ssl_certificate     /etc/ssl/certs/confluence.example.com.crt;    # with the chain
    ssl_certificate_key /etc/ssl/private/confluence.example.com.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    add_header Strict-Transport-Security "max-age=86400" always;

    location / {
        proxy_pass http://127.0.0.1:8090;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
        proxy_set_header Upgrade $http_upgrade;          # WebSockets for the editor
        proxy_set_header Connection $connection_upgrade;
        proxy_read_timeout 300s;
        client_max_body_size 100m;                       # not smaller than Confluence's attachment limit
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

Then set `proxyName`, `proxyPort`, `scheme` and `secure` in Confluence. See [Deployment](../../deploy/index.md#5-https). If the proxy runs on **another** server, the part to Confluence has no protection. Use TLS there too.

!!! warning "Strict-Transport-Security is hard to undo"
    Browsers then refuse HTTP for the time you set. Start with one day. Don't cover all sub-domains before **all** your sites use HTTPS.

Synchrony can't use HTTPS itself. Let Confluence pass on this traffic, which is the normal way, and keep port 8091 closed.

## Certificates That Confluence Must Trust

If the directory, mail server or database uses a certificate from your own authority, the log says `PKIX path building failed`.

1. Get the certificate of the **authority** from the team that runs it. Don't just take it from the connection: that could be the attacker's
2. Compare the fingerprint with them
3. Find the Java that Confluence uses: **General Configuration > System Information**
4. Add it on **every** node. `keytool` asks for the store's password:

```bash
sudo cp <java_home>/lib/security/cacerts <java_home>/lib/security/cacerts.before
sudo <java_home>/bin/keytool -importcert -alias <company_ca> -file <ca.crt> -keystore <java_home>/lib/security/cacerts
```

5. Restart the nodes, one after the other

!!! warning "An upgrade removes it"
    Each new Confluence brings its own Java. Add this step to your [upgrade plan](../../operations/install-upgrade/index.md).

Never turn off the certificate check to make an error go away.

## Database

- **PostgreSQL:** the address in `confluence.cfg.xml` ends with `?sslmode=verify-full`, and Confluence gets the authority's certificate. `require` encrypts, but doesn't check who answers
- **On disk:** encrypt the disk of the database server

!!! danger "Before you change `confluence.cfg.xml`"
    Stop Confluence, and make a copy of the file. In a cluster, change it in the shared home **and** in every local home. A mistake stops the start.

## Passwords in Files

From **9.1**, Confluence encrypts the passwords in its settings by itself: database, cluster, AWS and OpenSearch. You don't need a tool for that. The one on the old page doesn't exist.

- The keys are in the shared home: `secrets-config.yaml`, `keys/` and `secured/`
- **Back them up together with the settings.** Without them, Confluence can't start from a restored copy
- They're on the same server, so they help only if someone gets the file **without** the keys. Only the user of Confluence may read these folders
- For more safety, use **HashiCorp Vault** or **AWS Secrets Manager**

Source: [secured secrets](https://confluence.atlassian.com/doc/secured-secrets-by-default-1502349188.html).

## Attachments and Backups

| Where | How |
|---|---|
| Shared home | Encrypt the disk or the file server |
| NFS | The network must be closed, or use Kerberos (`krb5p`) |
| Amazon S3 | S3 encrypts new files by itself. Block public access |
| Backups | Encrypt them, and keep the key in **another** place |

An example for one backup folder. `age` is a small program that you install first. The private key isn't on this server:

```bash
tar -cf - -C /backup/confluence <date> | age -r <public_key> -o /offsite/confluence-<date>.tar.age
```

To test it, unpack it on the restore server, into a folder that only you can read. Don't write an open copy to `/tmp`.

## Mail

**General Configuration > Mail Servers:** use TLS, on port 465 or 587.

## Verify

```bash
curl -sI http://confluence.example.com | grep -i location                       # goes to https
openssl s_client -connect confluence.example.com:443 -servername confluence.example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -enddate
curl -sv --tlsv1.1 --tls-max 1.1 https://confluence.example.com/ 2>&1 | grep -i 'alert\|error'   # must fail
```

- **PostgreSQL:** `SELECT ssl, count(*) FROM pg_stat_ssl JOIN pg_stat_activity USING (pid) WHERE datname = 'confluence' GROUP BY ssl;` shows only `t`
- Send a test mail, and sync the directory
- Two people can edit one page: WebSockets work through the proxy

## See also

- [Hardening](../hardening/index.md)
- [Backup and Restore](../../operations/backup-restore/index.md)
- [Ports](../../architecture/ports.md)
