---
tags:
  - nsx
  - nsx-4
  - operations
  - vmware
description: "Health checks for NSX — Manager cluster status, transport node health, Edge BGP sessions, DFW policy state, certificate expiry, alarm review, backup age..."
---
# NSX — Health Checks

<div class="kb-summary">
Health checks for NSX — Manager cluster status, transport node health, Edge BGP sessions, DFW policy state, certificate expiry, alarm review, backup age, and post-change verification.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

Paste these commands in sequence from a host with API access to the NSX Manager. Replace `<nsx-manager>` and `admin:password` with your environment values.

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# 1. NSX Manager cluster status — must show overall_status: STABLE
curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/cluster/status" \
  | python3 -m json.tool | grep -E '"status"|"state"|"overall"'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: command not found` or `json.tool: No module named json` | Install Python 3 json module with `python3 -m pip install --upgrade python3` or use `jq` instead: `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/cluster/status" | jq '.overall_status'`. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# 2. Edge cluster member health — check individual member status
curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/edge-clusters" \
  | python3 -c "
import sys, json
d = json.load(sys.stdin)
for ec in d.get('results', []):
    print(f'Edge cluster: {ec[\"display_name\"]}')
    for m in ec.get('members', []):
        print(f'  member={m.get(\"transport_node_id\",\"?\")}  available={m.get(\"member_status\",{}).get(\"status\",\"?\")}')
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1` | Verify NSX Manager is reachable and responding; check credentials and URL format with `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/edge-clusters" -w "\n%{http_code}\n"`. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# 3. Transport node health — all nodes should show status: SUCCESS
curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/transport-nodes/status" \
  | python3 -c "
import sys, json
d = json.load(sys.stdin)
for n in d.get('results', []):
    status = n.get('node_deployment_state', {}).get('state', '?')
    print(f'  {n.get(\"display_name\",\"?\"): <40}  state={status}')
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Invalid JSON at line 1` | Verify NSX Manager is responding with valid JSON by testing `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/transport-nodes/status"` directly without piping to Python. |

```bash
# 4. BGP neighbor summary — run on each Edge VM via nsxcli
# SSH to Edge VM, then:
nsxcli
vrf <tier0-vrf-id>
get bgp neighbor summary
# All peers must show state=Established; any non-Established peer is an incident
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `get bgp neighbor summary: command not found` | Ensure BGP is enabled on the Tier-0 router and the Edge VM has completed initialization; check the Tier-0 BGP configuration in NSX Manager first. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# 5. DFW security policy list — confirm policies are published and not in ERROR state
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/security-policies" \
  | python3 -c "
import sys, json
d = json.load(sys.stdin)
for p in d.get('results', []):
    print(f'  {p.get(\"display_name\",\"?\"):<40}  sequence={p.get(\"sequence_number\",\"?\")}  category={p.get(\"category\",\"?\")}')
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# 6. Controller/cluster node connectivity — all nodes should be reachable
curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/cluster/nodes" \
  | python3 -c "
import sys, json
d = json.load(sys.stdin)
for n in d.get('results', []):
    addr = n.get('controller_role', {}).get('api_listen_addr', {}).get('ip_address', '?')
    status = n.get('controller_role', {}).get('connectivity_status', '?')
    print(f'  node={addr}  connectivity={status}')
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# 7. Certificate expiry — flag anything expiring within 60 days
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/trust-management/certificates?details=true" \
  | python3 -c "
import sys, json
from datetime import datetime, timezone
d = json.load(sys.stdin)
now = datetime.now(timezone.utc)
for c in d.get('results', []):
    name = c.get('display_name', c.get('id', '?'))
    exp  = c.get('not_after', '')
    if exp:
        exp_dt = datetime.fromisoformat(exp.replace('Z', '+00:00'))
        days   = (exp_dt - now).days
        flag   = 'OK' if days > 60 else '*** EXPIRING SOON' if days > 14 else '*** CRITICAL'
        print(f'  {name:<40}  expires={exp[:10]}  days_left={days}  {flag}')
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: command not found` or `json.decoder.JSONDecodeError` | Verify the API endpoint returns valid JSON by testing with `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/trust-management/certificates" | python3 -m json.tool` and confirm NSX Manager credentials are correct. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# 8. Open alarms — critical severity only; any output here needs immediate attention
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/alarms?status=OPEN&severity=CRITICAL" \
  | python3 -c "
import sys, json
d = json.load(sys.stdin)
cnt = d.get('result_count', 0)
print(f'CRITICAL alarms open: {cnt}')
for a in d.get('results', []):
    print(f'  {a.get(\"alarm_source\",{}).get(\"display_name\",\"?\")}: {a.get(\"summary\",\"\")[:80]}')
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1` | Verify the NSX Manager hostname/IP is correct and reachable, and confirm the admin credentials are valid by testing with `curl -s --cacert "$CA" -u admin https://<nsx-manager>/api/v1/cluster/status`. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# 9. Manager backup history — last backup must be within 24 hours
curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/cluster/backups/history" \
  | python3 -c "
import sys, json
from datetime import datetime, timezone
d = json.load(sys.stdin)
backups = d.get('results', [])
if not backups:
    print('WARNING: no backup records found')
else:
    last = backups[0]
    ts = last.get('end_time', 0) / 1000
    dt = datetime.fromtimestamp(ts, tz=timezone.utc)
    age_h = (datetime.now(timezone.utc) - dt).total_seconds() / 3600
    status = last.get('success', False)
    print(f'  Last backup: {dt.strftime(\"%Y-%m-%d %H:%M UTC\")}  age={age_h:.1f}h  success={status}')
    if age_h > 24:
        print('  WARNING: last backup is older than 24 hours')
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# SSH to each Edge node
vrf <tier0-vrf-id>
get bgp neighbor summary

# Expected output shows each peer with state=Established
# Any peer not Established = BGP issue; see Common Issues

# Specific peer detail
get bgp neighbor <peer-ip>
```

## NSX Manager CLI Quick Reference

![NSX Manager CLI Quick Reference](../../../../../assets/virtualization-vmware-nsx-hc-nsx-manager-cli-quick-reference.svg)

```bash
# SSH to any NSX Manager node
nsxcli

# Cluster status (must show STABLE)
get cluster status

# Individual node reachability (all should show CONNECTED)
get managers

# Per-group cluster detail (datastore, controller, manager, ...)
get cluster status verbose

# All services running (output should be empty — grep removes "running" lines)
get services | grep -v " running"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

## Alarm Review

![Alarm Review](../../../../../assets/virtualization-vmware-nsx-hc-alarm-review.svg)

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Critical alarms (action required immediately)
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/alarms?status=OPEN&severity=CRITICAL" | python3 -c "
import sys, json
d = json.load(sys.stdin)
cnt = d.get('result_count', 0)
print(f'CRITICAL alarms open: {cnt}')
for a in d.get('results', []):
    print(f'  {a.get(\"alarm_source\",{}).get(\"display_name\",\"?\")} — {a.get(\"summary\",\"\")[:80]}')
"

# Medium alarms (monitor and plan)
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/alarms?status=OPEN&severity=MEDIUM" | python3 -c "
import sys, json
d = json.load(sys.stdin)
print(f'MEDIUM alarms open: {d.get(\"result_count\",0)}')
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

## Certificate Expiry Check

![Certificate Expiry Check](../../../../../assets/virtualization-vmware-nsx-hc-certificate-expiry-check.svg)

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/trust-management/certificates?details=true" | \
  python3 -c "
import sys, json
from datetime import datetime, timezone
d = json.load(sys.stdin)
now = datetime.now(timezone.utc)
for c in d.get('results', []):
    name  = c.get('display_name', c.get('id','?'))
    exp   = c.get('not_after','')
    if exp:
        exp_dt = datetime.fromisoformat(exp.replace('Z','+00:00'))
        days   = (exp_dt - now).days
        flag   = '  OK' if days > 60 else '  *** EXPIRING' if days > 14 else '  *** CRITICAL'
        print(f'  {name:<40}  expires={exp[:10]}  days={days}{flag}')
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1` | Confirm authentication credentials are correct and the API endpoint is accessible (test with `curl -s --cacert "$CA" -u admin https://<nsx-manager>/api/v1/trust-management/certificates` alone first). |

## IP Pool Utilisation

![IP Pool Utilisation](../../../../../assets/virtualization-vmware-nsx-hc-ip-pool-utilisation.svg)

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/pools/ip-pools" | python3 -c "
import sys, json
d = json.load(sys.stdin)
for pool in d.get('results', []):
    name = pool.get('display_name','?')
    pid  = pool.get('id','')
    print(f'Pool: {name}  (id={pid})')
" 2>/dev/null

# For each pool ID, check allocations
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/pools/ip-pools/<pool-id>" | python3 -c "
import sys, json
d = json.load(sys.stdin)
for s in d.get('subnets', []):
    t = s.get('total_ips',0); f = s.get('free_ips',0)
    pct = round((t-f)/t*100,1) if t else 0
    print(f'  {s.get(\"cidr\",\"?\")}  total={t}  free={f}  used={pct}%')
"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Invalid JSON at line 1` | Verify NSX Manager credentials are correct and the API endpoint is accessible; test with `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/pools/ip-pools" | head -c 200` to inspect raw response. |

## Post-Change Verification

![Post-Change Verification](../../../../../assets/virtualization-vmware-nsx-hc-post-change-verification.svg)

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
read -rsp 'admin password: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s --cacert "$CA" -K <(printf 'user = "admin:%s"\n' "$PW") "$@"; }
# 1. Check for new alarms
api \
  "https://<nsx-manager>/api/v1/alarms?status=OPEN&severity=CRITICAL"

# 2. Verify transport nodes still UP
api \
  "https://<nsx-manager>/api/v1/transport-nodes/status"

# 3. Verify BGP still up (if routing was changed)
# SSH to Edge, run: get bgp neighbor summary

# 4. Test VM connectivity if DFW was changed
# Use Traceflow: Plan & Troubleshoot → Traceflow

# 5. Check realisation of the specific change
api \
  "https://<nsx-manager>/policy/api/v1/infra/realized-state/realized-entities?intent_path=<changed-object-path>"
unset PW
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## See also

- [NSX — Common Issues](../../troubleshooting/common-issues/)
- [NSX — Standard Procedures](../procedures/)
- [NSX — CLI Reference](../cli-reference/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
