---
tags:
  - aria-logs
  - operations
  - vmware
---
# Aria Operations for Logs — Install and Upgrade

*Applies to: VMware Aria 8.x*
![Aria Operations for Logs — Install and Upgrade](../../../../../assets/virtualization-vmware-aria-operations-for-logs-operations-in.svg)

```bash
CA=/path/to/vrli-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# From master node — confirm all cluster members
curl -s --cacert "$CA" -u admin \
  "https://vrli-prod-01.example.local/api/v2/cluster/nodes" | \
  jq '.nodes[] | {host: .hostname, state: .state, role: .role}'
```


```text title="Expected output"
{
  "host": "vrli-prod-01.example.local",
  "state": "ONLINE",
  "role": "MASTER"
}
{
  "host": "vrli-prod-02.example.local",
  "state": "ONLINE",
  "role": "WORKER"
}
{
  "host": "vrli-prod-03.example.local",
  "state": "ONLINE",
  "role": "WORKER"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Invalid JSON text at line 1` | Confirm the API endpoint is correct and the cluster is fully initialized; check logs with `tail -f /var/log/vrli/api.log`. |
    | `401 Unauthorized` | Verify the admin password is correct; test credentials with a simpler endpoint first. |
```bash
CA=/path/to/vrli-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
read -rsp 'admin password: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s --cacert "$CA" -K <(printf 'user = "admin:%s"\n' "$PW") "$@"; }
# Confirm version
api \
  "https://vrli-prod-01.example.local/api/v2/version" | jq '.version'

# Confirm cluster health
api \
  "https://vrli-prod-01.example.local/api/v2/cluster/nodes" | \
  jq '.nodes[] | {host: .hostname, state: .state, version: .version}'

# Confirm ingestion is running
api \
  "https://vrli-prod-01.example.local/api/v2/cluster/stats" | \
  jq '.eventsIngested'
unset PW
```


```text title="Expected output"
"8.10.2"
{
  "host": "vrli-prod-01.example.local",
  "state": "RUNNING",
  "version": "8.10.2"
}
{
  "host": "vrli-prod-02.example.local",
  "state": "RUNNING",
  "version": "8.10.2"
}
{
  "host": "vrli-prod-03.example.local",
  "state": "RUNNING",
  "version": "8.10.2"
}
1847293847
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Cannot index string with string "version"` | Verify the API endpoint is responding with valid JSON and the authentication credentials are correct; test with `curl -s --cacert "$CA" -u admin "https://vrli-prod-01.example.local/api/v2/version"` alone first. |
    | `curl: (401) Unauthorized` | Confirm the admin password is correct and the user account has API access permissions in Aria Operations for Logs. |
## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

!!! warning "Host enters maintenance mode"
    ESXi remediation puts hosts into maintenance mode, triggering DRS evacuation. Confirm DRS is Fully Automated and HA admission control is satisfied before starting.

---

## See also

- [Aria Operations for Logs — Health Checks](../health-checks/)
- [Aria Operations for Logs — Common Issues](../../troubleshooting/common-issues/)
- [Aria Ops for Logs — Procedures](../procedures/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
