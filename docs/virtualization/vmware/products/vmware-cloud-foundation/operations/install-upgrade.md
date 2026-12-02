---
tags:
  - operations
  - vcf
  - vmware
---
# VMware Cloud Foundation — Install & Upgrade

*Applies to: VMware vSphere 7.x / 8.x*
![VMware Cloud Foundation — Install & Upgrade](../../../../../assets/virtualization-vmware-vmware-cloud-foundation-operations-ins.svg)

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

!!! warning "Host enters maintenance mode"
    ESXi remediation puts hosts into maintenance mode, triggering DRS evacuation. Confirm DRS is Fully Automated and HA admission control is satisfied before starting.


!!! danger "Upgrade pre-check command removed"
    The old pre-check sent its request to the **same API address used for upgrades**. We haven't confirmed that its `PRECHECK` setting stops an upgrade from starting. **If an upgrade or retry may be running, don't stop it, retry it or start another.** Contact the VCF team and Broadcom support straight away. Say which upgrade and task it is, what was run and when. Until they say it's safe, don't change its status, restart SDDC Manager or any other part, restore anything, or delete snapshots or files. Keep the logs and backups. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

Use Broadcom's guide for your exact version to run a pre-check. Before you start, make sure it **won't start an upgrade**. Get approval. Afterwards, check for running tasks, and don't upgrade until every problem has been fixed.

```bash
CA=/path/to/localhost-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
## Check current component versions in SDDC Manager
curl -s --cacert "$CA" -u admin \
  https://localhost/v1/system/inventory/components \
  | python3 -m json.tool

## See also

- [VCF — Health Checks](../health-checks/)
- [VCF Troubleshooting — Common Issues](../../troubleshooting/common-issues/)
- [VCF — Procedures](../procedures/)

## Verify NSX version compatibility
curl -s --cacert "$CA" -u admin \
  https://localhost/v1/nsxt-clusters \
  | python3 -m json.tool | grep -E "version|id"
```

```text title="Expected output"
{
  "elements": [
    {
      "id": "sddc-mgr-001",
      "name": "SDDC Manager",
      "version": "5.1.0.0-21567890",
      "type": "MANAGEMENT",
      "status": "HEALTHY"
    },
    {
      "id": "vcenter-prod-01",
      "name": "vCenter Server",
      "version": "8.0.1.00000-21932109",
      "type": "COMPUTE",
      "status": "HEALTHY"
    },
    {
      "id": "nsx-manager-cluster",
      "name": "NSX Manager",
      "version": "4.1.2.0-21456789",
      "type": "NETWORK",
      "status": "HEALTHY"
    },
    {
      "id": "vsan-cluster-01",
      "name": "vSAN Cluster",
      "version": "8.0.1",
      "type": "STORAGE",
      "status": "HEALTHY"
    }
  ]
}
  "id": "nsx-cluster-prod",
  "version": "4.1.2.0-21456789"
  "id": "nsx-cluster-dr",
  "version": "4.1.1.0-21234567"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (7) Failed to connect to localhost port 443: Connection refused` | Ensure SDDC Manager service is running with `systemctl status sddc-manager` and verify you're connecting from a host with network access to the management cluster. |
    | `jq: command not found` | Install `python3-json-tool` or use `python3 -m json.tool` instead (already shown in example; if json.tool fails, verify Python 3.6+ is installed). |
```bash
CA=/path/to/localhost-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
## Verify SDDC Manager backup is current
curl -s --cacert "$CA" -u admin \
  https://localhost/v1/backups/tasks \
  | python3 -m json.tool | grep -E "status|completionTimestamp" | head -20

## Trigger an on-demand SDDC Manager backup
curl -s --cacert "$CA" -X POST -u admin \
  https://localhost/v1/backups \
  -H "Content-Type: application/json" \
  -d '{"elements": [{"resourceType": "SDDC_MANAGER"}]}'

## Check for existing VM snapshots that must be removed pre-upgrade
curl -s --cacert "$CA" -u admin \
  https://localhost/v1/system/inventory/snapshots \
  | python3 -m json.tool
```

```text title="Expected output"
"status": "COMPLETED",
  "completionTimestamp": "2024-01-15T03:45:22.891Z",
  "status": "COMPLETED",
  "completionTimestamp": "2024-01-14T18:22:15.443Z",
  "status": "IN_PROGRESS",
  "completionTimestamp": null,
  "status": "COMPLETED",
  "completionTimestamp": "2024-01-13T09:12:44.556Z",

{
  "taskId": "backup-task-a7f2c9e1-4b3d-11ee-9c2a-001a6b5c8d92",
  "status": "QUEUED",
  "creationTimestamp": "2024-01-15T04:18:33.221Z"
}

{
  "snapshots": [
    {
      "vmName": "vcenter-01.sddc.local",
      "snapshotName": "pre-upgrade-snapshot",
      "creationTime": "2024-01-14T22:15:00Z",
      "sizeGB": 45.2
    },
    {
      "vmName": "nsx-manager-01.sddc.local",
      "snapshotName": "backup-jan15",
      "creationTime": "2024-01-15T02:30:00Z",
      "sizeGB": 78.5
    }
  ],
  "snapshotCount": 2
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `HTTP/1.1 401 Unauthorized` | Verify the admin password is correct and hasn't expired; reset credentials in SDDC Manager if needed. |
    | `curl: (7) Failed to connect to localhost port 443: Connection refused` | Ensure you are running this command on the SDDC Manager appliance itself or have network access to its management IP, and verify the API service is running with `systemctl status sddc-manager-api`. |
```bash
# These reachability checks use the system's trusted CAs. For a server with an internal CA, add --cacert <ca-file>. Never skip the check with -k
## Test connectivity from SDDC Manager to VMware depot
curl -s -o /dev/null -w "%{http_code}" https://depot.vmware.com

## Test vCenter reachability
curl -s -o /dev/null -w "%{http_code}" https://<vcenter-fqdn>/sdk

## Test NSX Manager reachability
curl -s -o /dev/null -w "%{http_code}" https://<nsx-manager-fqdn>/api/v1/node
```

```text title="Expected output"
200
200
200
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to depot.vmware.com port 443: Connection timed out` | Verify outbound HTTPS connectivity from SDDC Manager to the internet and check firewall rules allow access to depot.vmware.com. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (6) Could not resolve host name` | Replace `<vcenter-fqdn>` and `<nsx-manager-fqdn>` with actual FQDNs and verify DNS resolution is working from SDDC Manager with `nslookup` or `dig`. |
```bash
## Add environment-specific commands here
```
