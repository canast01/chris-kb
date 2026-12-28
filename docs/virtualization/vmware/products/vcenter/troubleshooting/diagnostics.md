---
tags:
  - troubleshooting
  - vcenter
  - vmware
  - vsphere-8
search:
  boost: 1.5
description: "vCenter Server diagnostic commands: check disk partitions and service health with vmon-cli, tail vpxd.log and SSO logs, validate DNS and NTP, check..."
---
# vCenter — Diagnostics

<div class="kb-summary">
vCenter Server diagnostic commands: check disk partitions and service health with vmon-cli, tail vpxd.log and SSO logs, validate DNS and NTP, check certificate expiry with vecs-cli, diagnose SSO identity source with ldapsearch, query the vCenter REST API, run PowerCLI cluster health checks, and collect the VCSA support bundle.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>
![vCenter — Diagnostics](../../../../../assets/virtualization-vmware-vcenter-troubleshooting-diagnostics.svg)

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
step_1_check_disk_partitions_and_ser: "Step 1 — Check disk partitions and service health" {shape: rectangle}
step_2_review_key_log_files: "Step 2 — Review key log files" {shape: rectangle}
step_3_validate_dns_and_ntp: "Step 3 — Validate DNS and NTP" {shape: rectangle}
step_4_check_certificate_expiry: "Step 4 — Check certificate expiry" {shape: rectangle}
step_5_diagnose_sso_and_identity_sou: "Step 5 — Diagnose SSO and identity source" {shape: rectangle}
step_6_query_vcenter_rest_api_health: "Step 6 — Query vCenter REST API health" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> step_1_check_disk_partitions_and_ser: investigate
symptom -> step_2_review_key_log_files: investigate
symptom -> step_3_validate_dns_and_ntp: investigate
symptom -> step_4_check_certificate_expiry: investigate
symptom -> step_5_diagnose_sso_and_identity_sou: investigate
symptom -> step_6_query_vcenter_rest_api_health: investigate
step_1_check_disk_partitions_and_ser -> resolution
step_2_review_key_log_files -> resolution
step_3_validate_dns_and_ntp -> resolution
step_4_check_certificate_expiry -> resolution
step_5_diagnose_sso_and_identity_sou -> resolution
step_6_query_vcenter_rest_api_health -> resolution
```

## Before you begin

- **Access:** SSH to the VCSA appliance (root or administrator); vSphere Client admin credentials; VAMI access at `https://<vcenter>:5480`
- **Gather first:** the specific symptom (login failure, host disconnect, slow UI, task error), the affected object name or user account, and when the issue started
- **Scope:** confirm whether the issue affects one user, one host, one cluster, or the entire vCenter

---

## Step 1 — Check disk partitions and service health

Full partitions are the most common cause of cascading vCenter failures. Check before and after any service restart.

```bash
# SSH to VCSA as root
ssh root@<vcenter-ip>

# Partition usage — check ALL key partitions
df -h
```

Key partitions and alert thresholds:

| Partition | Purpose | Alert Threshold |
|---|---|---|
| `/storage/log` | vCenter and service logs | 80% |
| `/storage/db` | vCenter PostgreSQL database | 80% |
| `/storage/core` | Core appliance data, config | 80% |
| `/storage/seat` | Stats, events, alarms, and tasks DB | 80% |
| `/` | Root filesystem | 85% |

```bash
# Services monitored by vmon, then health of one service (KB 415673)
vmon-cli -l
vmon-cli -s vpxd
# Expected: RunState: STARTED and HealthState: HEALTHY
# Problem: any other RunState / HealthState — note which service

# Recent service events (for any stopped service)
journalctl -u vmware-vpxd -n 100 --no-pager | grep -i "error\|fail\|crash"
journalctl -u vmware-stsd -n 100 --no-pager | grep -i "error\|fail"

# Service-level status summary
# These are normally stopped if you don't use them: vmcam, vmware-imagebuilder, vmware-netdumper, vmware-rbd-watchdog, vmware-vcha
service-control --status --all

# Is /storage/log full? These only read. Delete nothing before you have a backup of vCenter
df -h /storage/log
du -a /storage/log | sort -n -r | head -20
find /storage/log -xdev -type f -name "*.tgz" -mtime +7 -exec ls -lh {} +
```

!!! danger "Look before you delete"
    Broadcom warns that deleting the wrong files can stop vCenter from working, and that you need a good backup first ([KB 313077](https://knowledge.broadcom.com/external/article/313077)). Old log bundles (`*.tgz`) can go, once you've checked that nobody needs them ([KB 318953](https://knowledge.broadcom.com/external/article/318953)). Old logs may be the only trace of the cause, so copy them away first. **Never delete a log that is in use.**


```text title="Expected output"
Output varies by environment and build; see https://knowledge.broadcom.com/external/article/415673/checking-a-service-health-state-in-vcent.html (vmon-cli -l / -s output) and https://knowledge.broadcom.com/external/article/344633/stopping-starting-or-restarting-vmware-v.html (service-control).
```

---

## Step 2 — Review key log files

```bash
# Core vCenter log — tasks, events, errors
tail -200 /var/log/vmware/vpxd/vpxd.log | grep -i "error\|fatal\|panic"

# Watch vpxd live during an operation
tail -f /var/log/vmware/vpxd/vpxd.log | grep -i "error\|fatal"

# SSO login failures
tail -200 /var/log/vmware/sso/vmware-identity-sts.log | grep -i "fail\|error\|bind"

# SSO admin server (token issuance failures)
tail -200 /var/log/vmware/sso/ssoAdminServer.log | grep -i "fail\|error"

# Certificate operations
tail -100 /var/log/vmware/vmcad/certificate-manager.log

# vSphere Client errors
tail -100 /var/log/vmware/vsphere-ui/logs/vsphere_client_virgo.log | grep -i "error\|exception"
```


```text title="Expected output"
Output varies by environment and build; see https://knowledge.broadcom.com/external/article/310254/enabling-debug-logging-for-sso-and-authe.html (SSO log files under /var/log/vmware/sso/ for 7.0/8.0/9.0).
```


!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Certificate validation error - cert expired on 2024-01-10` | Regenerate and install a new vCenter certificate using `/usr/lib/vmware-vmca/bin/certificate-manager` (KB 318946) or request a new one from your CA and import it. |

All logs on the VCSA appliance:

| Component | Primary Log Path |
|---|---|
| vpxd (core vCenter) | `/var/log/vmware/vpxd/vpxd.log` |
| SSO Security Token Service | `/var/log/vmware/sso/vmware-identity-sts.log` |
| SSO admin server | `/var/log/vmware/sso/ssoAdminServer.log` |
| vSphere Client | `/var/log/vmware/vsphere-ui/logs/vsphere_client_virgo.log` |
| Certificate manager | `/var/log/vmware/vmcad/certificate-manager.log` |
| PostgreSQL | `/var/log/vmware/vpostgres/postgresql-*.log` |
| vmdird (LDAP/vmdir) | `/var/log/vmware/vmdird/vmdird-syslog.log` |
| Lookup service | `/var/log/vmware/lookupsvc/lookup-service.log` |
| Appliance mgmt | `/var/log/vmware/applmgmt/applmgmt.log` |

---

## Step 3 — Validate DNS and NTP

DNS and NTP failures cascade into certificate, SSO, and agent failures.

```bash
# Forward DNS — vCenter must resolve its own FQDN
nslookup vcenter.example.local

# Reverse DNS — must resolve back to the FQDN
nslookup <vcenter-ip>
# Expected: match the forward FQDN — mismatch breaks certificate validation

# Test ESXi host resolution from vCenter
nslookup esxi-01.example.local

# NTP status
timedatectl
ntpq -pn
# Expected: one line starts with *, reach is 377, offset is small (milliseconds)
# To correct the time: https://<vcenter-fqdn>:5480 > Time > Edit
```

NTP drift over 5 minutes breaks Kerberos — SSO login failures for AD-backed accounts will occur. Fix NTP before investigating SSO.

---

## Step 4 — Check certificate expiry

```bash
# Machine SSL certificate expiry (what the browser connects to)
echo | openssl s_client -connect vcenter.example.local:443 \
    -servername vcenter.example.local 2>/dev/null \
    | openssl x509 -noout -dates
# Problem: notAfter date in the past

# VAMI certificate (port 5480)
echo | openssl s_client -connect vcenter.example.local:5480 2>/dev/null \
    | openssl x509 -noout -dates

# List all certificate stores on VCSA
/usr/lib/vmware-vmafd/bin/vecs-cli store list

# Machine SSL cert with expiry date
/usr/lib/vmware-vmafd/bin/vecs-cli entry list --store MACHINE_SSL_CERT --text \
    | grep -E "Alias|Subject|Not After"

# VMCA root certificate
/usr/lib/vmware-vmafd/bin/vecs-cli entry list --store TRUSTED_ROOTS --text \
    | grep -E "Alias|Subject|Not After"

# Solution user certificates
/usr/lib/vmware-vmafd/bin/vecs-cli entry list --store vpxd-extension --text \
    | grep -E "Alias|Not After"
```

Certificate renewals: **VAMI → `https://<vcenter>:5480` → Certificate Management** — shows all certs with expiry and a renewal button.

---

## Step 5 — Diagnose SSO and identity source

```bash
# SSO service health
service-control --status vmware-stsd

# SSO domain info
/usr/lib/vmware-vmafd/bin/vmafd-cli get-domain-name --server-name localhost

# Lookup service endpoint (must be reachable for SSO to work)
/usr/lib/vmware-vmafd/bin/vmafd-cli get-ls-location --server-name localhost

# Test LDAP connectivity to AD domain controller from VCSA
ldapsearch -x \
    -H ldaps://dc01.example.local:636 \
    -b "DC=corp,DC=local" \
    -D "svc-vcenter-ldap@corp.local" \
    -W \
    "(objectClass=*)" dn
# Error: LDAP_SERVER_DOWN = DC unreachable; LDAP_INVALID_CREDENTIALS = wrong svc account pw

# Check vmdir (embedded LDAP for vsphere.local) health
/usr/lib/vmware-vmafd/bin/dir-cli ssogroup list --login administrator@vsphere.local
```


```text title="Expected output"
Output varies by environment and build; see https://knowledge.broadcom.com/external/article/344633/stopping-starting-or-restarting-vmware-v.html (service-control) and https://knowledge.broadcom.com/external/article/318946/using-vsphere-certificate-manager-to-rep.html (vmafd-cli get-domain-name).
```


!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `vmware-stsd` reported as stopped | Start the Security Token Service with `service-control --start vmware-stsd` (KB 344633). |

---

## Step 6 — Query vCenter REST API health

```bash
CA=/path/to/vcenter-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Authenticate
TOKEN=$(curl -s --cacert "$CA" -u administrator@vsphere.local \
    -X POST https://vcenter.example.local/api/session | tr -d '"')

# Appliance system health (GET /api/appliance/health/system)
curl -s --cacert "$CA" -H "vmware-api-session-id: $TOKEN" \
    https://vcenter.example.local/api/appliance/health/system
# Expected: "green" (other values: yellow, orange, red, gray)

# List all hosts and their connection state
curl -s --cacert "$CA" -H "vmware-api-session-id: $TOKEN" \
    https://vcenter.example.local/api/vcenter/host | \
    python3 -c "
import json,sys
for h in json.load(sys.stdin):
    if h.get('connection_state') != 'CONNECTED':
        print(f\"PROBLEM: {h['name']} state={h.get('connection_state','?')}\")
"

# Delete session when done
curl -s --cacert "$CA" -H "vmware-api-session-id: $TOKEN" \
    -X DELETE https://vcenter.example.local/api/session
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## Step 7 — Run PowerCLI diagnostics

```powershell
# Connect
Connect-VIServer -Server vcenter.example.local

# Host connection states — should return empty in healthy env
Get-VMHost | Where-Object { $_.ConnectionState -ne "Connected" } |
    Select-Object Name, ConnectionState, PowerState

# Cluster HA and DRS state
Get-Cluster | Select-Object Name, HAEnabled, DrsEnabled, DrsAutomationLevel

# Datastore accessibility and capacity
Get-Datastore | Select-Object Name,
    @{N="Accessible";E={$_.ExtensionData.Summary.Accessible}},
    @{N="CapGB";E={[math]::Round($_.CapacityGB,1)}},
    @{N="FreeGB";E={[math]::Round($_.FreeSpaceGB,1)}},
    @{N="FreePct";E={[math]::Round($_.FreeSpaceGB/$_.CapacityGB*100,1)}} |
    Sort-Object FreePct

# Recent error events (last 6 hours)
Get-VIEvent -Start (Get-Date).AddHours(-6) |
    Where-Object { $_.GetType().Name -match "Error|Fault|Warning" } |
    Select-Object CreatedTime, UserName, FullFormattedMessage |
    Format-Table -Wrap

# Active alarms across all objects
Get-VM | Where-Object { $_.ExtensionData.TriggeredAlarmState.Count -gt 0 } |
    Select-Object Name, @{N="Alarms";E={$_.ExtensionData.TriggeredAlarmState.Count}}

# vCenter version
$global:DefaultVIServer | Select-Object Name, Version, Build
```

---

## Step 8 — Collect support bundle and escalation evidence

```bash
# Sign in to vCenter over SSH, type "shell", then run:
vc-support -l
```

```text title="What to look for"
The name of the finished bundle. It's saved in /storage/log.
Copy it to your computer, then delete it so the log disk doesn't fill up.
```

You can also use the management page (`https://<vcenter>:5480` → **Actions → Create Support Bundle**), or right-click the vCenter in the vSphere Client and choose **Export System Logs**.

Source: [Broadcom KB 330178](https://knowledge.broadcom.com/external/article/330178/collecting-diagnostic-information-for-vm.html).

Evidence to collect before escalation:

| Evidence Item | How to Collect |
|---|---|
| VCSA disk usage | `df -h` output |
| Service status | `service-control --status --all` output |
| vpxd.log excerpt | `tail -500 /var/log/vmware/vpxd/vpxd.log` |
| SSO log excerpt | `tail -200 /var/log/vmware/sso/vmware-identity-sts.log` |
| Certificate expiry | VAMI → Certificate Management screenshot |
| Recent error events | vCenter → Monitor → Events, last 24 hours |
| Failed tasks | vCenter → Monitor → Tasks, filter by Error |
| vCenter build number | `https://<vcenter>/ui` → Help → About |

---

## Log locations

| Component | Path | What to look for |
|---|---|---|
| vpxd (core) | `/var/log/vmware/vpxd/vpxd.log` | Task failures, API errors |
| SSO identity (STS) | `/var/log/vmware/sso/vmware-identity-sts.log` | LDAP bind errors, auth failures |
| SSO admin | `/var/log/vmware/sso/ssoAdminServer.log` | Token issuance failures |
| Certificate mgr | `/var/log/vmware/vmcad/certificate-manager.log` | Cert renewal and replacement |
| PostgreSQL | `/var/log/vmware/vpostgres/postgresql-*.log` | DB slow query and crash events |
| Lookup service | `/var/log/vmware/lookupsvc/lookup-service.log` | Endpoint registration errors |

---

## See also

- [vCenter Troubleshooting — Common Issues](common-issues.md)
- [vCenter — Escalation](escalation.md)

## Verify resolution

- `vmon-cli -s <service>` shows `RunState: STARTED` and `HealthState: HEALTHY` for vpxd and the other critical services (KB 415673)
- `df -h` shows all `/storage/*` partitions below 80% used
- `GET /api/appliance/health/system` returns `green`
- SSO login test: log out and log back in to vSphere Client — authentication succeeds
- `nslookup <vcenter-fqdn>` and reverse PTR match; `ntpq -pn` shows a line with `*` and a small offset
- The triggering event or alarm no longer appears in vCenter → Monitor → Events
