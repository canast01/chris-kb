---
tags:
  - san
  - security
description: "Install a CA-signed certificate in Nexus Dashboard 4.3.1, require TLS 1.3, protect backup keys, and check when a certificate ends."
---
# Cisco Nexus Dashboard — Encryption

<div class="kb-summary">
Certificates, encrypted connections and backup keys.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: right
a: "Add the\nCA certificate"
b: "Generate\na CSR"
c: "Your CA\nsigns it"
d: "Upload it"
e: "Attach to\nwebServer"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** a Super Administrator
- **Changes:** the web page is gone for a few seconds when you change its certificate
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

## Certificates

A new cluster uses a certificate that no browser trusts. **If people get used to clicking the warning away, they won't notice an attacker.** So replace it first.

1. **Admin > Certificate Management > CA Certificates**. Add the certificate of your CA, and all certificates in between. **This must be first**
2. **Certificate signing request (CSR) > Generate CSR**. Choose the role **System**, and enter the DNS name as common name
3. Let your CA sign it. The certificate needs all DNS names that people use, as *subject alternative names*
4. Upload it in **System Certificates**
5. In its row, choose **… > Manage Feature Attachments**, then **webServer**, and save
6. Load the page again

More: [Managing certificates](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/managing-certificates.html).

!!! warning "Certificates from 3.2 can be refused"
    From 4.1.1, Nexus Dashboard checks every rule in a certificate, such as what it may be used for. If it's refused, ask your CA for a new one for **server** use. **Don't turn off a check.**

## When Does It End?

From any computer:

```bash
openssl s_client -connect nd.example.com:443 -servername nd.example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -enddate -checkend 2592000
```

The last line says `Certificate will not expire` if it's good for 30 more days. From 4.2.1, Nexus Dashboard also warns you each day in the last 90 days.

**No output at all?** Then the connection failed. That isn't a good result.

## Allow Only New TLS

In **Admin > Users and Security**, in the security configuration, you can set the lowest version to **TLS 1.3**. Test your scripts first, because old ones can stop.

Check that old versions are refused:

```bash
nmap --script ssl-enum-ciphers -p 443 nd.example.com
```

TLSv1.0 and TLSv1.1 mustn't be in the list. Ask your security team before you scan.

## Connections to Other Systems

| Connection | Use |
|---|---|
| Switches | SNMPv3 with privacy, and SSH. **Never SNMPv1 or v2c** |
| LDAP | Port 636 |
| Backups | SFTP or SCP |
| Syslog | TLS, if your server supports it |

## Backup Keys

- Each backup needs an encryption key. **Without it, the backup is useless**
- Keep it in a vault, not on the cluster
- Telemetry data in full backups **isn't encrypted**. Encrypt that storage

See [Backup and Restore](../operations/backup-restore.md).

## Verify

- The browser shows no warning
- The certificate has more than 30 days left
- A second person can find the backup key

## See also

- [Authentication](authentication.md)
- [Hardening](hardening.md)
- [Ports](../architecture/ports.md)
