---
tags:
  - nsx
  - nsx-4
  - operations
  - vmware
description: "NSX health checks: one read-only script, the same checks by hand, BGP on an Edge node, and what to check after a change."
---
# NSX — Health Checks

<div class="kb-summary">
How to check that NSX is healthy: with one read-only script, or by hand with the API and the NSX command line.

*Applies to: NSX 9.x · NSX 4.2*
</div>

## Before you begin

- **Access:** the *Auditor* role is enough
- **CA file:** the CA certificate that signed the NSX Manager's certificate. Never skip the certificate check
- **Notes:** save the results, so that you can compare them later

---

## Run This Routine

Use the [NSX health script](scripts.md). It only reads:

```bash
python3 nsx_health.py nsx.example.com --ca-file corp-ca.pem --user audit-user
```

| Area | Healthy | Look here first if not |
|---|---|---|
| Manager cluster | `STABLE` | System → Appliances |
| Host and Edge nodes | none down, degraded or unknown | System → Fabric |
| Alarms | none open that are critical or high | Home → Alarms |
| BGP | every session `ESTABLISHED` | [BGP on an Edge node](#bgp-on-an-edge-node) |
| Certificates in use | more than 60 days left | [NSX — Encryption](../security/encryption.md) |
| Backups | a good one in the last 24 hours | [NSX — Backup and Restore](backup-restore.md) |
| IP pools | less than 80% used | Networking → IP Address Pools |

## The Same Checks by Hand

These need `curl` and `jq`:

```bash
NSX=nsx.example.com
CA=/path/to/corp-ca.pem     # never skip the check with -k
NSX_USER=audit-user
read -rsp 'Password: ' PW; echo     # not saved in the command history
api() { curl -sS --fail --cacert "$CA" -K <(printf 'user = "%s:%s"\n' "$NSX_USER" "$PW") "https://$NSX$1"; }

# Manager cluster and its groups
api /api/v1/cluster/status |
  jq '.detailed_cluster_status | {overall_status, groups: [.groups[] | {group_type, group_status}]}'

# Nodes: four numbers, not a list
api '/api/v1/transport-nodes/status?node_type=HOST' | jq .
api '/api/v1/transport-nodes/status?node_type=EDGE' | jq .

# Open alarms
api '/api/v1/alarms?status=OPEN&severity=CRITICAL,HIGH' | jq '.results[] | {severity, summary, node_display_name}'

# End dates of the certificates in use
api '/api/v1/trust-management/certificates?details=true' |
  jq -r '.results[] | select((.used_by // []) | length > 0) | "\(.display_name)  \([.details[].not_after] | min / 1000 | todate)"'

# Backups, newest first
api /api/v1/cluster/backups/history |
  jq '[.cluster_backup_statuses[] | {success, end: (.end_time / 1000 | todate)}] | sort_by(.end) | reverse'

unset PW
```

An empty answer doesn't mean "healthy". Look for an error message, and check that you can see any alarms, certificates and backups at all.

## BGP on an Edge Node

Sign in to the Edge node as `admin`. The NSX command line starts by itself.

```text
get logical-routers
vrf <number of the Tier-0 service router>
get bgp neighbor summary
```

Every neighbor should be `Established`. If one isn't, look at it alone:

```text
get bgp neighbor <ip-address>
```

## On an NSX Manager

Sign in as `admin`:

```text
get cluster status
get cluster status verbose
get services
```

The cluster and each group should be `STABLE`. A service that you don't use can be stopped, so compare the list with one from a healthy day.

## After a Change

1. Run the script again and compare the result with the one from before.
2. If you changed routing, look at BGP on **each** Edge node.
3. If you changed the firewall, test the real connection from a VM. Traceflow can show where a packet is dropped.

## Verify

- The script ends with `RESULT: OK`
- The numbers of nodes and BGP sessions are the ones that you expect

---

## See also

- [NSX — Scripts](scripts.md)
- [NSX — Common Issues](../troubleshooting/common-issues.md)
- [NSX — Procedures](procedures.md)
- [NSX — CLI Reference](cli-reference.md)
