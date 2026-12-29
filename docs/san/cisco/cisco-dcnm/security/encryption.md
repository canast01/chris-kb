---
tags:
  - san
  - security
description: "Replace the web certificate on a Cisco DCNM 11.5 appliance with a CA-signed one, check when it expires, and encrypt backups."
---
# Cisco DCNM — Encryption

<div class="kb-summary">
Replace the web certificate on a DCNM appliance, check when it expires, and encrypt backups.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
a: "Make the request on DCNM"
b: "Your CA signs it"
c: "Join the certificates in one file"
d: "Stop DCNM"
e: "Install the certificate"
f: "Start DCNM"
g: "Check it in a browser"
a -> b
b -> c
c -> d
d -> e
e -> f
f -> g
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **There are no more fixes or security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md), and use this page only until then.

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.x guides. Nothing here was run on a real DCNM server.

## Before you begin

- **Access:** root on the appliance, and someone who can sign certificates
- **Storage traffic:** DCNM isn't in the storage path. If it stops, hosts keep their storage
- **Changes:** get approval, and agree on a time, before you change anything

## Install a CA-Signed Certificate

These steps are for **one appliance**. For two servers, or for Windows and Linux, use [Cisco's certificate guide](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/san/cisco-dcnm-san-install-upgrade-guide-1154/certificates.html).

1. Make the request on the DCNM server. The key stays there, so you don't need to copy it:

```bash
appmgr afw gen-csr
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

2. Send the request to your certificate authority. It must match **this** server
3. You get up to three certificates: the server's, the intermediate and the root. Join them into **one `.pem` file**
4. Copy it to `/var/tmp` on the DCNM server
5. Install it. **DCNM is offline during this step:**

```bash
appmgr stop all
appmgr afw install-CA-signed-cert /var/tmp/<file>.pem
appmgr start all
appmgr afw show-cert-details
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

6. Open the web page in a browser. Check the name, the dates and that there's no warning
7. If you use the SAN Client, download it again

## Replace a Certificate Safely

**Don't use the old certificate example.** It saved an unencrypted private key in `/tmp`. It also put keystore passwords in commands, then restarted DCNM with no plan to undo the change.

1. Use Cisco's guide for your **exact version**. If it can create the key and request
   itself, use that so the key doesn't need to be copied.
2. If you have to create the key elsewhere, use your security team's approved tool. Keep the
   key in a **protected place that only approved people can open**. Don't put it in `/tmp`,
   email, chat or a ticket.
3. **Don't put key or keystore passwords in commands, scripts or logs.**
4. Check that the key and certificate match. Check every name people and tools use to
   connect, the whole certificate chain and the dates. **Don't turn off certificate
   checks.**
5. Back up the current setup safely, **including its key**. Plan how to undo the change if
   the new certificate doesn't work. Find out which monitoring, backup and recovery tools
   connect.
6. Get approval for a maintenance window, because the service may need to restart. Keep
   another way to sign in, and follow the product's steps.
7. Afterwards, check the certificate and every tool that connects. Remove any extra copies
   of the key safely, using your security team's rules.

If you used the old example with a real key or password, **tell your security team**. They
can decide whether to replace the certificate and key, and how to do it without stopping
other tools.

## Check When It Expires

Run this from another computer. It only reads the certificate:

```bash
openssl s_client -connect <dcnm-name>:443 -servername <dcnm-name> </dev/null 2>/dev/null | openssl x509 -noout -subject -enddate
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Put the date in your calendar, at least a month early. This shows the date, but it **doesn't** prove that the certificate is trusted.

## Encrypt a Backup

Make the backup with Cisco's `appmgr backup` first. Then encrypt the finished file:

```bash
( set -euo pipefail
BACKUP="<backup-file>"
RECIPIENT="<backup-key-id>"    # keep the private key on another system
[ -s "$BACKUP" ]
[ ! -e "$BACKUP.gpg" ]
sha256sum "$BACKUP" > "$BACKUP.sha256"
gpg --encrypt --recipient "$RECIPIENT" --output "$BACKUP.gpg" "$BACKUP"
[ -s "$BACKUP.gpg" ]
echo "Encrypted: $BACKUP.gpg"
)
```

```text title="Expected output"
Output varies. See: https://www.gnupg.org/documentation/manuals/gnupg/Operational-GPG-Commands.html
```

Copy both new files to another server. On the system that has the private key, decrypt a copy and compare its checksum. Don't delete the original until that works. Don't pipe a backup straight into `gzip` or `gpg` without `pipefail`: a failed backup can look like it worked.

## Verify

- The browser shows your certificate, with no warning
- Everything that connects to DCNM still works
- You can decrypt a test copy of a backup

## See also

- [Cisco DCNM — Hardening](hardening.md)
- [Cisco DCNM — Backup and Restore](../operations/backup-restore.md)
