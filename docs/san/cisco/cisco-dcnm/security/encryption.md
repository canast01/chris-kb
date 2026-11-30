---
tags:
  - san
  - security
---
# Cisco DCNM — Encryption

*Applies to: Cisco MDS / NX-OS*
![Cisco DCNM — Encryption](../../../../assets/san-cisco-cisco-dcnm-security-encryption.svg)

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

```bash
# Check DCNM certificate expiry
openssl s_client -connect dcnm-dc1.corp.example.com:443 \
  -servername dcnm-dc1.corp.example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -enddate

# Days until expiry
python3 -c "
from datetime import datetime
import subprocess
out = subprocess.run(['openssl','s_client','-connect',
  'dcnm-dc1.corp.example.com:443','-servername','dcnm-dc1.corp.example.com'],
  capture_output=True, input=b'')
cert = subprocess.run(['openssl','x509','-noout','-enddate'],
  input=out.stdout, capture_output=True).stdout.decode()
import re
d = re.search(r'notAfter=(.*)', cert).group(1).strip()
exp = datetime.strptime(d, '%b %d %H:%M:%S %Y %Z')
print(f'Expires in {(exp-datetime.utcnow()).days} days: {exp.date()}')
"
```


```text title="Expected output"
notAfter=Dec 15 23:59:59 2025 GMT
Expires in 287 days: 2025-12-15
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `unable to get local issuer certificate` | Add the DCNM root CA to your system's trusted certificate store or use `openssl s_client -connect dcnm-dc1.corp.example.com:443 -CAfile /path/to/ca-bundle.crt`. |
    | `Name or service not known` | Verify DNS resolution with `nslookup dcnm-dc1.corp.example.com` and confirm the DCNM hostname is correct and reachable from your network. |
## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [Cisco Dcnm — Hardening](../hardening/)
- [Cisco Dcnm — Authentication](../authentication/)
- [Cisco Dcnm — Access Control](../access-control/)
