---
tags:
  - aria-logs
  - operations
  - vmware
---
# Aria Operations for Logs — Scripts Reference

*Applies to: VMware Aria 8.x*
![Aria Operations for Logs — Scripts Reference](../../../../../assets/virtualization-vmware-aria-operations-for-logs-operations-sc.svg)

```bash
CA=/path/to/vrli-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
#!/usr/bin/env bash
# Usage: ./vrli-health.sh <vrli-fqdn> <username> <password>
VRLI=$1; USER=$2; PASS=$3

echo "=== Cluster Nodes ==="
curl -s --cacert "$CA" -u "$USER:$PASS" "https://$VRLI/api/v2/cluster/nodes" | \
  jq -r '.nodes[] | "\(.hostname)\t\(.state)\t\(.role)\t\(.version)"' | \
  column -t

echo ""
echo "=== Ingestion Stats ==="
curl -s --cacert "$CA" -u "$USER:$PASS" "https://$VRLI/api/v2/cluster/stats" | \
  jq '{eventsPerSecond: .eventsIngested, diskUsedPct: .diskUsagePercent,
       totalDiskGB: .totalDiskSpaceGB, usedDiskGB: .usedDiskSpaceGB}'

echo ""
echo "=== Active Alerts (Critical) ==="
curl -s --cacert "$CA" -u "$USER:$PASS" "https://$VRLI/api/v2/alerts?severity=critical&status=active" | \
  jq -r '.alerts[] | "\(.name)\t\(.timestamp)"' | column -t
```


```text title="Expected output"
=== Cluster Nodes ===
vrli-node-01.corp.local  ALIVE  MASTER  8.14.0.21045
vrli-node-02.corp.local  ALIVE  REPLICA  8.14.0.21045
vrli-node-03.corp.local  ALIVE  REPLICA  8.14.0.21045

=== Ingestion Stats ===
{
  "eventsPerSecond": 487293,
  "diskUsedPct": 73.4,
  "totalDiskGB": 2048,
  "usedDiskGB": 1502.7
}

=== Active Alerts (Critical) ===
Disk Space Critical Threshold Exceeded  2024-01-15T09:42:18Z
High Memory Pressure on Master Node     2024-01-15T08:31:05Z
Replication Lag Detected                2024-01-15T07:19:42Z
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Cannot index number with string "hostname"` | Verify the API endpoint returns the expected JSON structure by running `curl -s --cacert "$CA" -u "$USER:$PASS" "https://$VRLI/api/v2/cluster/nodes" | jq '.'` to inspect raw output. |
    | `curl: (7) Failed to connect to <vrli-fqdn> port 443: Connection refused` | Confirm VRLI service is running and accessible at the provided FQDN with `curl -s --cacert "$CA" https://$VRLI/api/health` before running the full script. |
```bash
CA=/path/to/vrli-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
#!/usr/bin/env bash
VRLI=$1; USER=$2; PASS=$3
OUTPUT="vrli-alerts-$(date +%Y%m%d).json"

curl -s --cacert "$CA" -u "$USER:$PASS" "https://$VRLI/api/v2/alerts" | jq '.' > "$OUTPUT"
echo "Exported $(jq '.alerts | length' "$OUTPUT") alert definitions to $OUTPUT"
```

```text title="Expected output"
Exported 247 alert definitions to vrli-alerts-20240115.json
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (6) Could not resolve host` | Verify the VRLI hostname is correct and resolvable (e.g., `nslookup $VRLI`). |
    | `jq: parse error: Invalid JSON text at line 1` | Ensure the API credentials are correct; a 401/403 response returns HTML instead of JSON. |
    | `command not found: jq` | Install jq on the system with `apt-get install jq` or `yum install jq`. |
```bash
CA=/path/to/vrli-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
#!/usr/bin/env bash
VRLI=$1; USER=$2; PASS=$3; WARN_PCT=${4:-75}

STATS=$(curl -s --cacert "$CA" -u "$USER:$PASS" "https://$VRLI/api/v2/cluster/stats")
USED_PCT=$(echo "$STATS" | jq '.diskUsagePercent // 0' | tr -d '"')

echo "Cluster disk used: ${USED_PCT}%"
if (( $(echo "$USED_PCT > $WARN_PCT" | bc -l) )); then
  echo "WARNING: Disk usage exceeds ${WARN_PCT}% — expand storage or reduce retention"
  exit 1
else
  echo "OK: Disk usage within threshold"
fi
```

```text title="Expected output"
Cluster disk used: 68%
OK: Disk usage within threshold
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: command not found` | Install jq on the system with `apt-get install jq` (Debian/Ubuntu) or `yum install jq` (RHEL/CentOS). |
    | `bc: command not found` | Install bc with `apt-get install bc` or `yum install bc` to enable floating-point arithmetic comparison. |
```bash
CA=/path/to/vrli-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
#!/usr/bin/env bash
VRLI=$1; USER=$2; PASS=$3

echo "=== Notification Channels ==="
curl -s --cacert "$CA" -u "$USER:$PASS" "https://$VRLI/api/v2/notification" | \
  jq -r '.notifications[] | "\(.name)\t\(.type)\t\(.enabled)"' | \
  column -t

# This sends a TEST notification to EVERY enabled channel. It may alert on-call teams
# or other people. Tell them first, and only run it with approval
curl -s --cacert "$CA" -u "$USER:$PASS" "https://$VRLI/api/v2/notification" | \
  jq -r '.notifications[] | select(.enabled == true) | .id' | \
  while read -r id; do
    RESULT=$(curl -s --cacert "$CA" -u "$USER:$PASS" -X POST \
      "https://$VRLI/api/v2/notification/$id/test" | jq -r '.status')
    echo "Channel $id: $RESULT"
  done
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed. A test result only shows that the channel accepted the test.
```

!!! danger "Command that changed every host removed"
    The old script replaced the log target on **every host PowerCLI found**, using one UDP server. It then reloaded logging. Its "OK" only meant the setting matched. **It didn't prove that logs arrived.** **If a change may have started, contact the logging and security teams straight away.** Check that recent test events from **every affected host** reach each approved log server. Don't delete local logs, restart logging again or send another list of servers. **If logs may have been lost or gone to the wrong place, or an attack may be involved, let the security team lead.** Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. The safety steps are general guidance, not a vendor procedure.

**To change where hosts send their logs:**

1. Save each host's current log targets in approved storage. **A new value may replace every existing target**, including security log servers.
2. Get the complete approved list from the logging and security teams, including the protocol and port. Check that the firewall allows it. Ask whether UDP is acceptable, because it can drop logs without warning.
3. Get approval. Change **one host**, using vCenter or Broadcom's guide for your version.
4. Send a test event, and check that it reaches **every** approved log server. Check that security alerts still work.
5. If anything fails or isn't clear, stop and get help. Change the next host only after the last one has passed.


## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## See also

- [Aria Operations for Logs — CLI Reference](../cli-reference/)
- [Aria Ops for Logs — Procedures](../procedures/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
