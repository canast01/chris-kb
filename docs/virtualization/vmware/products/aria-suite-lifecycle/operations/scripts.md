---
tags:
  - aria-lcm
  - operations
  - vmware
description: "Scripts reference covering Pre-Upgrade Disk Check, Environment Health Summary, Bulk Locker Password Export (Alias List), NTP Validation Across All Product..."
---
# Aria Suite Lifecycle — Scripts

<div class="kb-summary">
Scripts reference covering Pre-Upgrade Disk Check, Environment Health Summary, Bulk Locker Password Export (Alias List), NTP Validation Across All Product Nodes, Trigger Upgrade via API (Non-Interactive).

*Applies to: Aria LCM 8.x*
</div>
![Aria Suite Lifecycle — Scripts](../../../../../assets/virtualization-vmware-aria-suite-lifecycle-operations-script.svg)

  LCM Automation Scripts

---

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Environment Health Summary

Queries LCM API and prints the health status of all environments and products.

```bash
CA=/path/to/lcm-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
#!/usr/bin/env bash
# Usage: ./lcm-health-summary.sh <lcm-fqdn> <username> <password>
LCM=$1; USER=$2; PASS=$3

TOKEN=$(curl -s --cacert "$CA" -X POST "https://$LCM/lcm/authz/api/v2/login" \
  -H 'Content-Type: application/json' \
  -d "{\"username\":\"$USER\",\"password\":\"$PASS\"}" | jq -r '.token')

echo "=== LCM Environment Health ==="
curl -s --cacert "$CA" -H "x-xenon-auth-token: $TOKEN" \
  "https://$LCM/lcm/lcmservice/api/v2/environments" | \
  jq -r '.[] | "Environment: \(.environmentName)  Health: \(.environmentHealth)"'

echo ""
echo "=== Running Requests ==="
curl -s --cacert "$CA" -H "x-xenon-auth-token: $TOKEN" \
  "https://$LCM/lcm/lcmservice/api/v2/requests?state=RUNNING" | \
  jq -r '.[] | "[\(.requestType)] ID:\(.requestId)  Started:\(.startTime)"'

echo ""
echo "=== Disk Usage on LCM Appliance ==="
df -h / /data /var/log 2>/dev/null | column -t
```


```text title="Expected output"
=== LCM Environment Health ===
Environment: prod-vcenter-01  Health: HEALTHY
Environment: prod-vcenter-02  Health: HEALTHY
Environment: staging-env  Health: DEGRADED
Environment: dr-site  Health: UNKNOWN

=== Running Requests ===
[UPGRADE] ID:req-2024-08-15-001  Started:2024-08-15T09:32:14.521Z
[PATCH] ID:req-2024-08-15-002  Started:2024-08-15T10:18:47.893Z

=== Disk Usage on LCM Appliance ===
Filesystem     Size  Used  Avail  Use%  Mounted on
/dev/sda1      50G   38G   9.2G   82%  /
/dev/sdb1      500G  412G  65G    87%  /data
/dev/sdc1      100G  94G   3.2G   97%  /var/log
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `jq: parse error: Invalid JSON text at line 1` | Verify the LCM token is valid by checking credentials and confirming the LCM service is responding with valid JSON. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (7) Failed to connect to <lcm-fqdn> port 443: Connection refused` | Confirm the LCM FQDN is correct, resolvable, and the LCM appliance is running and accessible on port 443. |
---

## Bulk Locker Password Export (Alias List)

Exports the list of password aliases and associated usernames stored in Locker (values are never exposed via API).

```bash
CA=/path/to/lcm-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
#!/usr/bin/env bash
LCM=$1; USER=$2; PASS=$3

TOKEN=$(curl -s --cacert "$CA" -X POST "https://$LCM/lcm/authz/api/v2/login" \
  -H 'Content-Type: application/json' \
  -d "{\"username\":\"$USER\",\"password\":\"$PASS\"}" | jq -r '.token')

echo "alias,username,description"
curl -s --cacert "$CA" -H "x-xenon-auth-token: $TOKEN" \
  "https://$LCM/lcm/locker/api/v2/passwords" | \
  jq -r '.passwords[] | [.alias, .userName, .description] | @csv'
```


```text title="Expected output"
alias,username,description
"vcenter-admin","administrator@vsphere.local","vCenter root password"
"esxi-root","root","ESXi host root credential"
"nsxt-admin","admin","NSX-T manager admin account"
"vsan-witness","root","vSAN witness node access"
"backup-svc","backup_user","Automated backup service account"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Cannot index string with string "token"` | Verify the LCM hostname is correct and the login endpoint is reachable; the response is likely an error message, not JSON. |
    | `curl: (7) Failed to connect to <LCM>: Name or service not known` | Ensure the LCM hostname or IP address is resolvable and the LCM appliance is running and network-accessible. |
---

## NTP Validation Across All Product Nodes

After LCM deploys products, verify NTP sync on all appliances to prevent certificate failures.

```bash
#!/usr/bin/env bash
# Usage: ./ntp-check.sh
# Edit NODES to match your environment
NODES=(
  "lcm-prod-01.example.local"
  "vidm-prod-01.example.local"
  "vrops-prod-01.example.local"
  "vrops-prod-02.example.local"
  "vra-prod-01.example.local"
  "vrli-prod-01.example.local"
)

for node in "${NODES[@]}"; do
  echo -n "$node: "
  ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 root@"$node" \
    "chronyc tracking 2>/dev/null | grep 'System time'" 2>/dev/null || echo "SSH failed"
done
```


```text title="Expected output"
lcm-prod-01.example.local: System time   : 0.000000234 seconds fast of NTP time
vidm-prod-01.example.local: System time   : -0.000000891 seconds slow of NTP time
vrops-prod-01.example.local: System time   : 0.000000156 seconds fast of NTP time
vrops-prod-02.example.local: SSH failed
vra-prod-01.example.local: System time   : 0.000001023 seconds slow of NTP time
vrli-prod-01.example.local: System time   : 0.000000445 seconds fast of NTP time
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `SSH failed` | Verify SSH key-based authentication is configured for root on the target node, or add the node's IP to `/etc/hosts` if DNS resolution is failing. |
    | `Permission denied (publickey,password)` | Ensure the root user's SSH public key is in `/root/.ssh/authorized_keys` on each target node with correct permissions (600). |
    | `connect timed out` | Increase the `ConnectTimeout` value or verify network connectivity and firewall rules allow SSH (port 22) from the LCM appliance to all nodes. |
---

## Trigger Upgrade via API (Non-Interactive)

**Don't start an upgrade with a script from this page.**


!!! danger "Upgrade script removed"
    The old script could start an upgrade **without checking approval, backups, snapshots or pre-upgrade results**. If the request failed, it could still say "Upgrade triggered". It could also keep checking forever, so someone might start the upgrade again. It took the password as part of its command and skipped certificate checks. **If an upgrade may be running, don't stop it, retry it or start another.** Contact the Aria team and Broadcom support. Say what was run and when, even if the script stopped or showed an error. Don't restart anything, restore a backup or delete snapshots. **If a password or token may have been exposed, let the security team lead.** Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Before an Aria upgrade:**

1. Use Broadcom's guide for your exact versions. Check what each product supports, the upgrade order and every product that depends on it.
2. Check health, space, certificates, passwords and running tasks. Make backups the way the guide says, and test a restore in a safe, separate place. **A snapshot doesn't replace a backup.**
3. Run the official pre-checks, and wait for them to finish. Check each result and fix every problem. **A blank, old or unfinished result isn't a pass.**
4. Get approval, agree on when to stop and have support contacts ready. Start the upgrade once from the product's menus.
5. Check its progress in the product. If it fails, stops or isn't clear, **don't retry it**. Keep the logs and contact support. Afterwards, test every product, sign-in and connection.

---

## See also

- [Aria Suite Lifecycle — CLI Reference](../cli-reference/)
- [Aria Suite Lifecycle — Procedures](../procedures/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
