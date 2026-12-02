---
tags:
  - architecture
  - dell
description: "Integrations reference covering VMware Integration, Backup Integration, CloudIQ Monitoring, Active Directory / LDAP, Integration Topology and 1 more..."
---
# PowerMax — Integrations


<div class="kb-summary">
Integrations reference covering VMware Integration, Backup Integration, CloudIQ Monitoring, Active Directory / LDAP, Integration Topology and 1 more sections.

*Applies to: PowerMax 2500 / 8500*
</div>
![PowerMax — Integrations](../../../../../assets/storage-dell-powermax-architecture-integrations.svg)




```d2
direction: right

powermax: PowerMax {
  uni: Unisphere :8443\nREST API {shape: rectangle}
  array: Array {shape: cylinder}
  uni -> array
}

vmware: VMware {
  vc: vCenter\nSPBM / SRM {shape: rectangle}
  esx: ESXi Hosts\nVMFS / vVols {shape: rectangle}
}

backup: Backup {
  vbr: Veeam / NetBackup\nCommVault {shape: rectangle}
}

monitor: Monitoring {
  ciq: CloudIQ\n(SaaS) {shape: rectangle}
}

directory: Directory {
  ad: Active Directory\n/ LDAP {shape: rectangle}
}

vmware.vc -> powermax.uni: VASA / SRA
vmware.esx -> powermax.array: FC / NVMe-oF
backup.vbr -> powermax.uni: REST API
monitor.ciq -> powermax.uni: telemetry
directory.ad -> powermax.uni: LDAPS :636
```

## VMware Integration

PowerMax integrates with VMware vSphere via several paths:

- **VMFS datastores over FC/iSCSI**: Present thin devices to ESXi hosts via masking views. Use PowerPath/VE as the multipath driver for automated path failover and load balancing across directors.
- **vVols (Virtual Volumes)**: PowerMax supports VMware vVols with the Dell VASA Provider. vVols map individual VM disk objects directly to PowerMax thin devices, enabling per-VM storage policies and snapshot integration.
- **vSphere Storage Policy Based Management (SPBM)**: Dell Storage Provider publishes PowerMax capabilities (SLO, SRDF, SnapVX) as datastore capabilities. Assign VM storage policies that map to PowerMax SLOs.
- **VAAI (VMware APIs for Array Integration)**: PowerMax supports VAAI primitives — Hardware Accelerated Copy, Hardware Accelerated Move, Hardware Accelerated Locking — to offload VMFS clone and snapshot operations onto the array.
- **Site Recovery Manager (SRM)**: PowerMax SRDF integrates with VMware SRM via the Dell Storage Replication Adapter (SRA). SRM automates failover and failback of VM groups using SRDF pairs.

## Backup Integration

**DD Boost / NetBackup / Avamar**:
- Use SnapVX snapshots as backup source; integrate with Veritas NetBackup or Dell Avamar backup-from-snapshot workflows.
- Linked clones from SnapVX sessions can be mounted on media servers to offload backup I/O from production volumes.

**Veeam Backup & Replication**:
- Veeam integrates with PowerMax via the Dell PowerMax Plugin for Veeam. This allows Veeam to orchestrate SnapVX snapshots for application-consistent backups.
- Veeam mounts linked snapshot clones to proxy servers, avoiding production I/O impact.

**CommVault**:
- CommVault IntelliSnap supports PowerMax SnapVX for array-based snapshot backup. Configure the PowerMax array in CommVault → Storage → Arrays with the SE API credentials.

## CloudIQ Monitoring

Dell CloudIQ provides SaaS-based proactive monitoring and anomaly detection for PowerMax:

- **Setup**: Register the array in CloudIQ via Unisphere → Connectivity → CloudIQ. Requires outbound HTTPS (port 443) to `cloudiq.dell.com`.
- **Capabilities**: Capacity forecasting, performance anomaly detection, SRDF health scoring, and proactive alert notifications.
- **SupportAssist integration**: CloudIQ uses SupportAssist telemetry data. Ensure SupportAssist is enabled on the array.
- **Dashboards**: Per-SID health score, capacity trending, and workload analysis available in the CloudIQ portal.

## Active Directory / LDAP

Unisphere for PowerMax supports LDAP and Active Directory for administrator authentication:

- Configure under Unisphere → Settings → Security → LDAP.
- Map AD groups to Unisphere roles: `StorageAdmin`, `SecurityAdmin`, `Operator`, `Monitor`.
- Use a service account with read-only LDAP bind permissions; avoid using a personal account.
- Test LDAP connectivity with `ldapsearch` before completing configuration to avoid lockout.
- Retain at least one local admin account as a break-glass credential in the password vault.

## Integration Topology

```d2
direction: right

vmware: VMware Layer {
  vc: vCenter\n(SPBM / SRM) {shape: rectangle}
  esx: ESXi Hosts\n(VMFS / vVols) {shape: rectangle}
  vasa: VASA Provider\n(Dell) {shape: rectangle}
  sra: SRA Adapter\n(SRM failover) {shape: rectangle}
}

backup: Backup Layer {
  vbr: Veeam / NetBackup\n/ CommVault {shape: rectangle}
  proxy: Backup Proxy\n(linked clone) {shape: rectangle}
}

monitor: Monitoring Layer {
  ciq: CloudIQ\n(SaaS — dell.com) {shape: rectangle}
  sa: SupportAssist\n(auto SR creation) {shape: rectangle}
}

directory: Directory Layer {
  ad: Active Directory\n/ LDAP {shape: rectangle}
}

powermax: PowerMax Array {
  uni: Unisphere\nREST API :8443 {shape: rectangle}
  array: PowerMax Array {shape: cylinder}
  snapvx: SnapVX Engine {shape: rectangle}
  uni -> array
  array -> snapvx
}

vmware.vc -> vmware.vasa: VASA capabilities
vmware.vasa -> powermax.uni
vmware.esx -> powermax.array: FC / NVMe-oF
vmware.sra -> powermax.uni: REST API
backup.vbr -> powermax.uni: REST API\nsnap establish/link
backup.proxy -> powermax.array: FC / iSCSI\nlinked clone
powermax.uni -> monitor.ciq: HTTPS telemetry
powermax.uni -> monitor.sa: call-home
directory.ad -> powermax.uni: LDAPS :636
```

## REST API

PowerMax exposes a REST API through Unisphere for PowerMax (RESTAPI):

```plantuml
@startuml
participant "Automation Client" as Client
participant "Unisphere :8443" as UNI
participant "PowerMax Array" as ARRAY

Client -> UNI : POST /restapi/system/Version\n(Basic Auth)
UNI --> Client : 200 OK + session cookie

Client -> UNI : GET /restapi/91/system/symmetrix\n(cookie)
UNI -> ARRAY : query array list
ARRAY --> UNI : SID list
UNI --> Client : 200 OK + symmetrixId[]

Client -> UNI : POST /sloprovisioning/symmetrix/{SID}/storagegroup\n{storageGroupId, slo, srp}
UNI -> ARRAY : create storage group
ARRAY --> UNI : created
UNI --> Client : 201 Created
@enduml
```

```bash
CA=/path/to/unisphere-host-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
read -rsp 'admin password: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s --cacert "$CA" -K <(printf 'user = "admin:%s"\n' "$PW") "$@"; }
# Base URL format
https://<unisphere-host>:8443/univmax/restapi/<version>/

# Authentication: HTTP Basic or session token
# Obtain a session token
api -X POST \
  https://<unisphere-host>:8443/univmax/restapi/system/Version

# List all arrays visible to this Unisphere instance
api \
  https://<unisphere-host>:8443/univmax/restapi/91/system/symmetrix

# Get storage group details
api \
  https://<unisphere-host>:8443/univmax/restapi/91/sloprovisioning/symmetrix/<SID>/storagegroup/<sg-name>

# Create a new storage group (POST with JSON body)
api -X POST \
  -H "Content-Type: application/json" \
  -d '{"storageGroupId":"<sg-name>","slo":"Diamond","srp":"SRP_1"}' \
  https://<unisphere-host>:8443/univmax/restapi/91/sloprovisioning/symmetrix/<SID>/storagegroup
unset PW
```


```text title="Expected output"
{
  "version": "9.1.0.0",
  "release": "PowerMax OS 9.1",
  "build_number": "9.1.0.0.0.0.20230415"
}

{
  "symmetrixId": [
    "000296900123",
    "000296900456",
    "000296900789"
  ]
}

{
  "storageGroupId": "prod-db-sg",
  "slo": "Diamond",
  "srp": "SRP_1",
  "num_of_vols": 24,
  "cap_gb": 2048,
  "reserved_cap_percent": 10,
  "compression": true,
  "replication": {
    "mode": "Synchronous",
    "remote_symmetrix": "000296900456"
  }
}

{
  "storageGroupId": "new-app-sg",
  "slo": "Diamond",
  "srp": "SRP_1",
  "num_of_vols": 0,
  "cap_gb": 0,
  "compression": true,
  "creation_time": "2024-01-15T09:42:33Z"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error":"401 Unauthorized"}` | Verify the admin credentials are correct and the user has API access permissions in Unisphere. |
    | `{"error":"404 Not Found","message":"symmetrix <SID> not found"}` | Confirm the SID exists by running the list arrays command first and use the correct symmetrix ID from the output. |
- API version is included in the URL path (e.g., `91` for v9.1). Increment for newer Unisphere releases.
- Use the interactive API documentation at `https://<unisphere-host>:8443/univmax/restapi/docs`.
- For programmatic automation, use the `PyU4V` Python library (open source, maintained by Dell): `pip install PyU4V`.

---

## See also

- [Powermax — How It Works](../how-it-works/)
- [Powermax — Design Standards](../design-standards/)
