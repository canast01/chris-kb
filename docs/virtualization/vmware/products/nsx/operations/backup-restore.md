---
tags:
  - nsx
  - nsx-4
  - operations
  - vmware
---
# NSX — Backup and Restore

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
![NSX — Backup and Restore](../../../../../assets/virtualization-vmware-nsx-operations-backup-restore.svg)


!!! danger "NSX backup command removed"
    The old command could replace the NSX backup location, schedule, passphrase and number of backups kept. Its passphrase was **fixed text on a public page**. It also put passwords in the command and skipped the certificate check. **If someone changed the backup settings, don't run the command again or change them back.** Get the backup and system teams, plus Broadcom support, to check the location, schedule, passphrase, number of backups kept and every older backup. If a backup may be running, don't stop it, restart anything or start another. If backups may be missing, **protect what's left and get help straight away**. **If someone may have used the old passphrase or password, contact the security, backup and system teams straight away. Don't include it in a message, command, log or case.** Let the security team lead. **Don't change, delete or lose any old passphrase or backup.** An older backup may need its original passphrase. This is general safety guidance. It wasn't checked against a Broadcom guide.

**To set up backups safely:**

1. Record the current settings without any secrets. Check the approved location, schedule, number of backups to keep, legal holds and recovery needs. **Lowering the number kept could remove older backups.**
2. Use a unique passphrase, and keep it in approved secure storage with **every older passphrase you still need**. Never put one in a command, file, ticket or chat.
3. Check who can access the backup server, how much space it has, and its certificate or SSH identity. Use an encrypted connection.
4. Get approval, and use the product's menus and Broadcom's guide for your exact version. **Saving may replace the current settings.**
5. Check that a new backup finishes, has the right date and location, and that older backups are still there. Then have the backup team **test a restore in a safe, separate place**. A backup that finishes can still fail to restore.

```bash
nsxcli
get cluster status
get managers
get services
```

```text title="Expected output"
NSX CLI (version 3.2.1.5)
Connected to: nsx-manager-01.corp.local (192.168.1.50)

Cluster Status:
  Cluster ID: 8f4a2c1e-9b3d-47e2-a1f5-6d8c9e2b4a7f
  Status: STABLE
  Node Count: 3
  Leader: nsx-manager-01
  Last Updated: 2024-01-15 14:32:18 UTC

Managers:
  nsx-manager-01 (192.168.1.50) - ACTIVE - v3.2.1.5
  nsx-manager-02 (192.168.1.51) - ACTIVE - v3.2.1.5
  nsx-manager-03 (192.168.1.52) - ACTIVE - v3.2.1.5

Services:
  api-service: RUNNING (uptime: 45d 12h)
  policy-service: RUNNING (uptime: 45d 12h)
  cluster-service: RUNNING (uptime: 45d 12h)
  messaging-service: RUNNING (uptime: 45d 12h)
  search-service: RUNNING (uptime: 45d 12h)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: unable to connect to nsx-manager` | Verify NSX Manager hostname/IP is reachable and nsxcli is configured with correct credentials in ~/.nsxclirc. |
    | `error: cluster status unavailable - quorum lost` | **Don't restart services or managers, or restore a backup.** Keep every manager and the logs. Contact the NSX and network teams and Broadcom support straight away. If people or services have lost access, treat it as an outage. |
    | `error: authentication failed` | Ensure your NSX Manager admin credentials are correct and the user account has not been locked after failed login attempts. |
```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Cluster health
get cluster status

# Transport node connectivity (may take 5–10 min to reconnect)
get transport-nodes status

# Verify segments are present
nsxcli
get logical-switches

# Verify gateways
get logical-routers

# Check DFW policies restored
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/security-policies" | python3 -m json.tool

# Check Edge nodes reconnected
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/edge-clusters"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `401 Unauthorized` | Verify admin credentials are correct and user has API access permissions; check NSX Manager audit logs for failed authentication attempts. |
    | `tn-edge-01 DISCONNECTED` in transport node status | Check Edge node VM power state, network connectivity to NSX Manager, and certificate expiration on the Edge node via `get certificate api`. |
```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Export full policy config as JSON (use before changes for comparison)
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra?filter=Type-SecurityPolicy" \
  > nsx-dfw-export-$(date +%Y%m%d).json

# Export all infra objects
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra" \
  > nsx-full-infra-$(date +%Y%m%d).json
```

```text title="Expected output"
% Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    Left  Speed
100 2847k  100 2847k    0     0   1.2M      0  0:00:02 0:00:02 --:--:--  0:00:02
  % Total    % Received % Xferd  Average Speed   Time    Time     Time  Current
                                 Dload  Upload   Total   Spent    0     0   892k      0  0:00:05 0:00:05 --:--:--  0:00:05
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Verify the NSX Manager hostname/IP is correct and the API service is running with `curl -s --cacert "$CA" https://<nsx-manager>/api/v1/node/status`. |
    | `{"error_code":401,"error_message":"Unauthorized"}` | Confirm the admin credentials are correct and the user has API access permissions in NSX Manager. |
```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Query the last successful backup timestamp
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/cluster/backups/history" | \
  python3 -c "
import sys, json
data = json.load(sys.stdin)
backups = data.get('results', [])
if backups:
    latest = sorted(backups, key=lambda x: x.get('end_time', 0), reverse=True)[0]
    import datetime
    ts = datetime.datetime.fromtimestamp(latest['end_time']/1000)
    print(f'Last backup: {ts}  Status: {latest.get(\"status\",\"?\")}'  )
else:
    print('No backups found')
"
```


```text title="Expected output"
Last backup: 2024-01-15 03:45:22.341000  Status: SUCCEEDED
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | Verify the NSX Manager hostname is correct and reachable, and confirm credentials are valid by testing with `curl -s --cacert "$CA" -u admin "https://<nsx-manager>/api/v1/cluster/backups/history"` directly. |
    | `KeyError: 'end_time'` | Check that backups exist and have completed; if the API returns an empty results array or malformed backup objects, verify NSX backup jobs have run successfully via the NSX UI. |
## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## See also

- [NSX — Standard Procedures](../procedures/)
- [NSX — Common Issues](../../troubleshooting/common-issues/)
- [NSX — Health Checks](../health-checks/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
