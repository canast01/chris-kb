---
tags:
  - operations
  - san
---
# Cisco Nexus Dashboard — Operations Health Checks

*Applies to: Cisco MDS / NX-OS*

Log in to a node as `rescue-user`, then run:

```bash
acs health
acs show cluster
acs show nodes
acs version
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

!!! danger "Don't reset a cluster that isn't healthy"
    `acs reboot clean` **erases all Nexus Dashboard data on the node**, and
    `acs reboot factory-reset` resets the node. Don't use either to fix an unhealthy
    cluster: you could permanently lose data. Contact Cisco TAC instead. On a
    single-node cluster, `acs reboot clean` can also break the cluster (CSCwt42224).


```d2
direction: right

run_this_routine: "Run This Routine" {shape: rectangle}
verify: "Verify" {shape: rectangle}

run_this_routine -> verify
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

1. Nexus Dashboard UI → System → Services — verify all platform services show **Running**; any Stopped or Error state needs investigation
2. Nexus Dashboard → Sites — confirm all registered sites show **Connected**; Disconnected sites block policy deployment
3. NDFC → Fabric Builder → switch inventory — verify all fabric switches appear as **Managed** with no discovery errors
4. NDFC → Fabric → deployment status — check for any switches with **pending** or **failed** configuration deployments; resolve before next change window
5. Nexus Dashboard → Alerts → open alarms — filter Critical and Major severity; review, assign, and escalate unacknowledged alarms
6. NDFC → Operations → Backup — confirm last successful backup timestamp is within the last 24 hours; trigger manual backup if overdue
7. SSH to each ND node: `df -h /data` — alert and escalate if any node filesystem usage exceeds **80%** (Elasticsearch fills fast)

See [Backup and Restore](../../operations/backup-restore/). Check the backup history in the web interface, and test the backup storage under **Admin > System Settings**.

```bash
# Check ND UI certificate expiry
openssl s_client -connect nd-dc1.corp.example.com:443 \
  -servername nd-dc1.corp.example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -dates

# Days until expiry
python3 -c "
from datetime import datetime
import subprocess, re
r = subprocess.run(['openssl','s_client','-connect','nd-dc1.corp.example.com:443',
  '-servername','nd-dc1.corp.example.com'], capture_output=True, input=b'')
c = subprocess.run(['openssl','x509','-noout','-enddate'], input=r.stdout, capture_output=True).stdout.decode()
d = re.search(r'notAfter=(.*)', c).group(1).strip()
exp = datetime.strptime(d, '%b %d %H:%M:%S %Y %Z')
print(f'Expires in {(exp - datetime.utcnow()).days} days ({exp.date()})')
"
# Alert if < 60 days remaining
```

```text title="Expected output"
notBefore=Aug 15 09:22:14 2023 GMT
notAfter=Aug 14 09:22:14 2025 GMT
Expires in 47 days (2025-08-14)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `unable to get local issuer certificate` | Add the Nexus Dashboard root CA certificate to your system's trusted store or use `openssl s_client -connect nd-dc1.corp.example.com:443 -CAfile /path/to/ca-bundle.crt` to bypass validation. |
    | `Name or service not known` | Verify DNS resolution with `nslookup nd-dc1.corp.example.com` and ensure the hostname matches your ND deployment's FQDN. |
    | `Connection refused` | Confirm the Nexus Dashboard UI is running and accessible on port 443 with `nc -zv nd-dc1.corp.example.com 443` before checking the certificate. |

Log in to a node as `rescue-user`, then run:

```bash
acs health
acs show nodes
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Nexus Dashboard — Procedures](../procedures/)
- [Nexus Dashboard — CLI Reference](../cli-reference/)
- [Nexus Dashboard — Common Issues](../../troubleshooting/common-issues/)
