---
tags:
  - nsx
  - nsx-4
  - troubleshooting
  - vmware
search:
  boost: 2
---
# NSX — Common Issues

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
![NSX — Common Issues](../../../../../assets/virtualization-vmware-nsx-troubleshooting-common-issues.svg)

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Step 1 — Confirm the VM's segment and gateway IP
# Check segment config in NSX Manager UI or API
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/segments/<segment-id>"

# Step 2 — Check DFW on the VM's ESXi host
# SSH to the ESXi host running the VM
summarize-dvfilter | grep <vm-name>
vsipioctl getrules -f <filter-name>
vsipioctl getstats -f <filter-name>

# Look for a DENY or DROP rule with non-zero packet count
# The last rule (65535) being hit with high counts = default deny is blocking

# Step 3 — Traceflow from the VM to the gateway
# NSX Manager UI: Plan & Troubleshoot → Traceflow
# Source: VM vNIC, Destination: gateway IP, Protocol: ICMP
```


```text title="Expected output"
{
  "resource_type": "Segment",
  "id": "segment-prod-web-01",
  "display_name": "Production-Web-Tier",
  "subnets": [
    {
      "gateway_address": "192.168.10.1/24",
      "network": "192.168.10.0/24"
    }
  ],
  "connectivity_path": "/infra/tier-1s/tier1-prod",
  "state": "realized"
}

VM: prod-web-vm-04
   Module ID: 4262, Slot: 1, Generation: 3
   Filter: DVFILTER-FWPOLICY-prod-web-vm-04-eth0

Filter: DVFILTER-FWPOLICY-prod-web-vm-04-eth0
  Rule 100 (ALLOW TCP 443): packets=45821, bytes=28934012
  Rule 200 (ALLOW TCP 80): packets=12043, bytes=5621847
  Rule 65535 (DEFAULT DENY): packets=3847, bytes=284956
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `summarize-dvfilter: command not found` | Ensure you are SSH'd directly to the ESXi host (not vCenter) and running as root or with appropriate privileges. |
    | `vsipioctl: No such file or directory` | Verify the filter name matches exactly (case-sensitive) and that the DFW module is loaded on the ESXi host with `esxcli system module list | grep dfwpf`. |
```bash
# From an NSX Edge node CLI
# Tunnel endpoints (TEPs) on this node
get vteps

# Tunnel ports and BFD sessions to remote TEPs — look for DOWN sessions
get tunnel-ports
get bfd-sessions

# From the ESXi host — verify TEP IP is assigned
esxcli network ip interface ipv4 get | grep vmk

# Test TEP reachability
vmkping -I vmk<n> <remote-tep-ip>

# Test with the right MTU
vmkping -I vmk<n> -d -s 1572 <remote-tep-ip>
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Request timed out.` | Verify network connectivity between TEP hosts, check firewall rules allow UDP 6081 (VXLAN), and confirm the remote TEP IP is reachable via `ping` from the ESXi management network first. |
    | `vmkping: Unknown option` | Use correct vmkping syntax with interface flag as `-I vmk<n>` (capital I) and ensure the vmkernel port exists (`esxcli network ip interface list`). |
```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
read -rsp 'admin password: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s --cacert "$CA" -K <(printf 'user = "admin:%s"\n' "$PW") "$@"; }
# Step 1 — Confirm the policy is published (not in draft)
api \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/security-policies/<policy-id>"
# Check: "publish_state": "realized"

# Step 2 — Check realisation status on the transport node
api \
  "https://<nsx-manager>/policy/api/v1/infra/realized-state/realized-entities?intent_path=<policy-path>"

# Step 3 — Check rules on the ESXi host
# SSH to ESXi host running the VM
summarize-dvfilter | grep <vm-name>
vsipioctl getrules -f <filter-name> | grep <rule-id>

# Step 4 — Check group membership
# Is the VM actually in the security group referenced by the rule?
api \
  "https://<nsx-manager>/policy/api/v1/infra/domains/default/groups/<group-id>/members/virtual-machines"
unset PW
```

```text title="Expected output"
{
  "resource_type": "SecurityPolicy",
  "id": "policy-001",
  "display_name": "prod-web-tier-policy",
  "publish_state": "realized",
  "path": "/infra/domains/default/security-policies/policy-001",
  "rules": [
    {
      "id": "rule-1",
      "display_name": "allow-http",
      "action": "ALLOW",
      "sequence_number": 0
    }
  ]
}

Realized state check:
{
  "results": [
    {
      "entity_type": "SecurityPolicy",
      "state": "REALIZED",
      "realization_specific_identifier": "policy-001"
    }
  ]
}

ESXi dvfilter summary:
vm-prod-web-01 VNic:4 Enabled:true NumFilters:2 Filters:nsx-dvfilter-generic,nsx-dvfilter-fwall

vsipioctl getrules output:
Rule ID: rule-1 | Action: ALLOW | Direction: IN_OUT | Protocol: TCP | Port: 80 | Source: 10.0.1.0/24

Group membership check:
{
  "results": [
    {
      "external_id": "vm-prod-web-01",
      "display_name": "vm-prod-web-01",
      "resource_type": "VirtualMachine"
    }
  ],
  "result_count": 1
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `HTTP 404 Not Found` | Verify the policy-id, group-id, and filter-name are correct and exist in the NSX Manager inventory. |
    | `summarize-dvfilter: command not found` | SSH directly to the ESXi host (not vCenter) where the VM is running, as this command is only available on ESXi. |
```bash
# From any reachable Manager node
nsxcli
get cluster status
get managers

# Check services on this node
get services
get service http
get service manager
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `nsxcli: command not found` | SSH to an NSX Manager node directly (not a vCenter or ESXi host) and ensure you have manager-level credentials. |
    | `Error: Unable to connect to cluster` | Verify network connectivity to the Manager node on port 5480 and confirm the cluster status is STABLE before retrying. |
    | `Error: Service manager is DOWN` | Restart the manager service with `restart service manager` and check system logs via `get log-file manager.log` if the service fails to come back up. |
```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Check transport node state details
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/transport-nodes/<tn-id>/state"

# Check the specific error message
# It will indicate which step failed: VIB install, TEP IP allocation, etc.

# On the ESXi host (SSH)
esxcli software vib list | grep -i nsx
# If VIBs are missing or showing wrong version, re-run preparation

# Check IP pool has available IPs
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/policy/api/v1/infra/ip-pools/<pool-id>/ip-allocations"
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 REST API reference: https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/9.1.0/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `HTTP 401 Unauthorized` | Verify the admin credentials are correct and the user has API access permissions in NSX Manager. |
    | `"error_message": "NSX VIB installation failed"` with `"failed_step": "VIB_INSTALL"` | SSH to the ESXi host and check `/var/log/esxupdate.log` for the specific VIB installation error, then re-run host preparation from NSX Manager. |
```bash
# SSH to Edge node
get cpu-stats
get dataplane cpu stats

# Load balancer status and virtual servers on this Edge
get load-balancers status
get load-balancer <lb-uuid> virtual-servers stats
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
diagnostic_flow: "Diagnostic Flow" {shape: rectangle}
verify_resolution: "Verify resolution" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> diagnostic_flow: investigate
symptom -> verify_resolution: investigate
diagnostic_flow -> resolution
verify_resolution -> resolution
```

## Diagnostic Flow

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

---

## Before you begin

- **Access:** SSH to vCenter Shell and ESXi hosts; vSphere Client read access
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

---

## See also

- [NSX Data Plane — Internals](../../../../internals/nsx-data-plane/)
- [NSX — Operations](../../operations/)
- [Scenarios — NSX Connectivity Broken](../../../../topics/scenarios/nsx-connectivity-broken/)

---

## Verify resolution

- **Alarms cleared:** Home → Alarms — the triggering alarm is no longer active
- **Event log:** confirm no new related error events in the last 5 minutes
- **Safe check:** check the status without changing anything. Don't repeat a recovery, failover, deletion or other live change just to prove the fix worked
- **Monitor:** leave the vSphere Client open for 10 minutes and confirm the issue does not recur
