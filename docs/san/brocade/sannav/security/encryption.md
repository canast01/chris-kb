---
tags:
  - san
  - security
description: "Replace the self-signed web certificate on a Brocade SANnav 3.0.x server, check when it expires, and see which traffic is encrypted."
---
# Brocade SANnav — Encryption

<div class="kb-summary">
Replace the web certificate on a SANnav server, check when it expires, and see what is encrypted.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: down
k: "Create the key and request"
c: "Your CA signs it"
t: "Test the key and chain"
r: "Replace it in the menu"
v: "Check the browser and switches"
k -> c
c -> t
t -> r
r -> v
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** the `sannavmgr` account, and someone who can sign certificates
- **Storage traffic:** SANnav manages the switches. If it's down, storage traffic normally keeps going
- **Changes:** SANnav restarts when you replace the certificate

!!! warning "Old commands and menus were removed"
    Older versions of this page had folders, commands and menu names that we couldn't find in Broadcom's guides. **Don't use saved copies.**

## What Is Encrypted

| Traffic | Encrypted? |
|---|---|
| Browser to SANnav | Yes, with HTTPS. TLS 1.3, or 1.2 if needed |
| SANnav to the switches | Yes, if you chose HTTPS during installation. SNMP uses version 3 |
| Performance data from the switches | Yes |
| Syslog from the switches | Only with secure syslog, port 6514 |
| Syslog that SANnav forwards | **No** |
| Backup files | Don't assume so. Keep them in a protected place |

SANnav doesn't encrypt the storage traffic itself. See [Fabric OS encryption](../../fabric-os/security/encryption.md).

## Check the Certificate

```bash
openssl s_client -connect <sannav-name>:443 -servername <sannav-name> </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

The self-signed certificate from the installation lasts **13 months**. Broadcom recommends replacing it with one from your own certificate authority (CA).

## Prepare the New One

The certificate needs:

- A key of at least **2048 bits**, RSA or EC
- The server's **full name** as the common name, and as a Subject Alternative Name (secure syslog needs it)
- The CA's root and intermediate certificates, joined into one file. Keep that file **under 13.65 KB**, or performance data stops
- The private key in its own file, with no certificate inside

If your security team has a tool for this, use it. Otherwise, create the key **on the SANnav server**, so that you never have to copy it:

```bash
umask 077
mkdir -p "$HOME/certificates" && cd "$HOME/certificates"
openssl req -newkey rsa:2048 -nodes -keyout sannav.key -out sannav.csr \
  -subj "/CN=<sannav-full-name>" -addext "subjectAltName=DNS:<sannav-full-name>"
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Send **only** `sannav.csr` to your CA. **Never send the key** by email, chat or ticket, and don't put it in `/tmp`.

When the certificate comes back, check that it matches the key. The two results must be the same:

```bash
openssl x509 -in sannav.crt -noout -pubkey | openssl sha256
openssl pkey -in sannav.key -pubout | openssl sha256
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## Replace the Certificate

1. Make a [backup](../operations/backup-restore.md#back-up-now), and save the current certificate and key safely
2. Tell people that SANnav will restart
3. As `sannavmgr`, open the menu:

```bash
cd <install_home>/bin
./sannavcc
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

4. Choose **7) Manage SANnav Security Configurations**
5. Choose **2** to replace the certificate, and enter the full paths of the key and the certificate
6. Wait for SANnav to start again. It can take 15 minutes
7. If the switches use **secure syslog**, import the new CA certificate on them too, then restart SANnav's services

Clean up extra copies of the key, using your security team's rules.

## If a Key Was Exposed

Older versions of this page put a private key in `/tmp`. **If you used that, tell your security team.** They can decide whether to replace the key and certificate.

## Verify

- The browser shows the new certificate, with no warning
- Charts and alerts still arrive
- The new end date is in your calendar

## See also

- [Brocade SANnav — Hardening](hardening.md)
- [Brocade SANnav — Common Issues](../operations/common-issues.md)
- [Broadcom — Managing signed certificates](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal/3-0-1x/v23724104/v24282502.html)
