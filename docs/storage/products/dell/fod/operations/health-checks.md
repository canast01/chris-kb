---
tags:
  - dell
  - operations
description: "Dell FoD health checks: SCG connectivity status, entitlement consumption review in CloudIQ, capacity threshold alerts, and monthly usage validation."
---
# FOD — Health Checks

<div class="kb-summary">
Dell FoD health checks: SCG connectivity status, entitlement consumption review in CloudIQ, capacity threshold alerts, and monthly usage validation.

*Applies to: Dell FOD*
</div>

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Run This Routine

1. **Enabled features:** `symcfg -sid <sid> list -fod` — review all enabled FOD features
2. **Feature licence expiry:** check FOD licence expiry dates — flag any expiring in <90 days
3. **Feature utilisation:** verify FOD-enabled features are actually in use (to justify renewal)
4. **Licence compliance:** confirm number of licensed features does not exceed entitlement
5. **Renew pending:** check for FOD features with upcoming renewal dates in Unisphere
6. **Audit log:** review FOD activation/deactivation log for unauthorised changes

---

## Daily Checks

![Daily Checks](../../../../../assets/storage-dell-fod-hc-daily-checks.svg)

| Check | Command | Notes |
|---|---|---|
| [ ] Check if FOD burst is currently active on any array | | burst should only be active if a planned workload increase justified it |
| [ ] Review what percentage of the burst ceiling is consumed | | flag if above 80% of the burst allowance |
| [ ] Confirm whether the current month's consumption report is available | | |
| [ ] Check that base capacity allocation has not changed unexpectedly | | |

## Health Check Commands

![Health Check Commands](../../../../../assets/storage-dell-fod-hc-health-check-commands.svg)

```bash
CA=/path/to/unisphere-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Authenticate to Unisphere REST API
read -rsp '<user> password: ' PW; echo   # typed, not saved in shell history or the command line
TOKEN=$(curl -s --cacert "$CA" -X POST \
  "https://<unisphere_ip>:8443/univmax/restapi/version/system/login" \
  -H "Content-Type: application/json" \
  --data @<(printf '{"username":"<user>","password":"%s"}' "$PW") | jq -r '.token')
unset PW

# Get FOD/flex capacity status for the array
curl -s --cacert "$CA" \
  -H "Authorization: ${TOKEN}" \
  -H "Content-Type: application/json" \
  "https://<unisphere_ip>:8443/univmax/restapi/100/sloprovisioning/symmetrix/<sid>" | \
  jq '{sid: .symmetrixId, total_usable_cap_gb: .total_usable_cap_gb, total_subscribed_cap_gb: .total_subscribed_cap_gb}'

# Get SRP details to review burst and allocated capacity
curl -s --cacert "$CA" \
  -H "Authorization: ${TOKEN}" \
  -H "Content-Type: application/json" \
  "https://<unisphere_ip>:8443/univmax/restapi/100/sloprovisioning/symmetrix/<sid>/srp/<srp_id>" | \
  jq '{srp: .srpId, reserved_cap_percent: .reserved_cap_percent, total_usable_cap_gb: .srp_capacity.usable_total_tb}'
```


```text title="Expected output"
{
  "sid": "000297900001",
  "total_usable_cap_gb": 524288,
  "total_subscribed_cap_gb": 387291
}
{
  "srp": "SRP_1",
  "reserved_cap_percent": 10,
  "total_usable_cap_gb": 512
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: error (at <stdin>:1): Cannot index null with string "symmetrixId"` | Verify the TOKEN variable was populated successfully by checking authentication credentials and Unisphere connectivity with `echo $TOKEN`. |
    | `curl: (7) Failed to connect to <unisphere_ip> port 8443: Connection refused` | Confirm Unisphere IP address is correct, the service is running (`systemctl status unisphereapi` on the Unisphere host), and port 8443 is accessible from your client. |
## Change Readiness

- [ ] Estimate expected capacity growth from the planned workload increase (in TB)
- [ ] Confirm the FOD burst ceiling is sufficient to cover the planned increase without being exceeded
- [ ] If the planned increase is expected to be sustained (not a temporary burst), notify the Dell account team to discuss adjusting the base contracted capacity
- [ ] Confirm the billing implications are understood — sustained burst usage is charged at the burst rate
- [ ] Document the current base and burst consumption figures before the workload change

## Post-Change Validation

![Post-Change Validation](../../../../../assets/storage-dell-fod-hc-post-change-validation.svg)

- [ ] FOD burst consumption returns to the pre-change baseline after any temporary workload increase
- [ ] Burst is not active where it was not expected to be
- [ ] Monthly consumption report updated to reflect any intentional capacity changes
- [ ] Dell account team notified if sustained capacity increase is expected to exceed the contracted base
- [ ] Capacity planning records updated with new baseline figures

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Fod — Procedures](../procedures/)
- [Fod — CLI Reference](../cli-reference/)
- [Fod — Common Issues](../../troubleshooting/common-issues/)
