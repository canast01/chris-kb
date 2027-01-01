---
tags:
  - architecture
  - vcenter
  - vmware
  - vsphere-8
description: "How vCenter is built: its services and their start order, vCenter HA, sizes, ports and important logs."
---
# vCenter — How It Works

<div class="kb-summary">
How vCenter is built: its services and their start order, vCenter HA, sizes, ports and important logs.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
c: "You: browser, scripts,\nbackup software"
v: "vCenter"
h: "ESXi hosts"
n: "Active Directory, DNS,\ntime, backup storage"
c -> v: "443"
v -> h: "443, 902"
v -> n
```

All ports are on the [Ports](ports.md) page.

## Deployment Model

vCenter Server is delivered as the **vCenter Server Appliance (VCSA)** — a Photon OS-based virtual appliance. Since vCenter 7.0, the Platform Services Controller (PSC) is embedded directly in the appliance (external PSC is deprecated). The embedded database is PostgreSQL.

A single VCSA manages the full vSphere inventory: datacenters, clusters, hosts, VMs, datastores, networks, and policies.

## Core Services

| Service | Description |
|---|---|
| vCenter Server Appliance (VCSA) | The main management appliance; Photon OS-based |
| vpxd | Core vCenter daemon — inventory, scheduling, HA/DRS orchestration |
| vSphere Client | HTML5 web UI at `https://<vcenter>/ui` |
| Embedded PSC / SSO | Authentication, SSO domain, VMCA certificate authority, licensing |
| vPostgres (PostgreSQL) | Embedded database — vCenter inventory, events, tasks |
| vAPI Endpoint | Modern REST API at `https://<vcenter>/api` |
| Lookup Service | Service registry for all vCenter components |
| Certificate Manager (VMCA) | Issues and renews certificates for VCSA and ESXi hosts |
| Backup Scheduler | Built-in file-based backup via VAMI |

## Main Dependencies

| Dependency | Notes |
|---|---|
| DNS | Forward and reverse resolution required for VCSA FQDN and all ESXi hosts |
| NTP | Time sync mandatory; skew > 5 minutes breaks Kerberos and SSO |
| Authentication Source | AD/LDAP identity source for user authentication |
| Management Network | VCSA must be reachable from all ESXi hosts on port 443; hosts reachable on 902 |
| Storage | VCSA runs as a VM; requires reliable datastore access |
| Certificate Trust | All services use TLS; expired certificates cascade into auth failures |

---

## vCenter HA (VCHA)

VCHA provides active/passive failover for the VCSA itself. Three nodes required:

- **Active** — serves all management traffic
- **Passive** — hot standby, continuously replicates from active
- **Witness** — tie-breaker for split-brain; can be a small VM (2 vCPU / 1 GB RAM)

Shared storage is **not** required — replication is network-based over a dedicated HA network. When the active node fails, the passive one takes over by itself. **vCenter is away for some minutes.** Your virtual machines keep running. Use at least the size *Small*, and less than 10 ms of delay between the nodes ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-1/vsphere-availability/vcenter-server-high-availability/plan-the-vcenter-ha-deployment/vcenter-ha-hardware-and-software-requirements.html)).

---

## Service Startup Order

When all services need restarting they must be restarted in a particular order, so Broadcom recommends either rebooting the appliance from VAMI or stopping and then starting all services from the shell ([KB 344633](https://knowledge.broadcom.com/external/article/344633/stopping-starting-or-restarting-vmware-v.html)):

```bash
# Restart all services: stop all, then start all (KB 344633)
service-control --stop --all && service-control --start --all

# Preview what --start --all would do without running it
service-control --start --all --dry-run

# Verify
service-control --status --all
```


```text title="Expected output"
Output varies by environment and build; see https://knowledge.broadcom.com/external/article/344633/stopping-starting-or-restarting-vmware-v.html (service list for 7.x/8.x and service-control usage).
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `vmware-vpxd` does not start | Check `service-control --status vmware-stsd` and `service-control --status vmware-vpostgres`, then retry `service-control --start vmware-vpxd` (KB 344633). |

---

## Sizing

| Size | Hosts, up to | VMs, up to | CPUs | Memory | Disk, version 8 | Disk, version 9 |
|---|---|---|---|---|---|---|
| Tiny, for a lab | 10 | 100 | 2 | 14 GB | 579 GB | 619 GB |
| Small | 100 | 1,000 | 4 | 21 GB | 694 GB | 734 GB |
| Medium | 400 | 4,000 | 8 | 30 GB | 908 GB | 933 GB |
| Large | 1,000 | 10,000 | 16 | 39 GB | 1,358 GB | 1,383 GB |
| X-Large | 2,000 (9.0: 2,500) | 35,000 (9.0: 45,000) | 24 | 58 GB | 2,283 GB | 2,308 GB |

Sources: Broadcom for [CPU and memory in 9.0](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/vcenter-installation-and-setup/deploying-the-vcenter-server-appliance/vcenter-server-appliance-requirements/vcenter-server-appliance-hardware-requirements.html), [CPU and memory in 8.0](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-installation-and-setup/deploying-the-vcenter-server-appliance/vcenter-server-appliance-requirements/vcenter-server-appliance-hardware-requirements.html), [disks in 8.0](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-installation-and-setup/deploying-the-vcenter-server-appliance/vcenter-server-appliance-requirements/vcsa-storage-requirements.html) and [disks in 9.0](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/vcenter-installation-and-setup/deploying-the-vcenter-server-appliance/vcenter-server-appliance-requirements/vcenter-server-appliance-requirement-2.html). These are the default disk sizes. Broadcom's 9.0 disk page still says 2,000 hosts for X-Large.

A host with more than 512 LUNs and 2,048 paths needs at least *Large*.

---

## Failure Domains

| Failure | Impact | Recovery |
|---|---|---|
| vCenter failure | Hosts and VMs continue running; HA/DRS stop; no management plane | Restore VCSA from backup or VCHA failover |
| PSC/SSO failure | Authentication failures; vSphere Client inaccessible | Restart SSO services; fix identity source |
| Database failure | vCenter services crash | Restore from last backup |
| VCHA passive failure | No impact to active; witness still provides quorum | Repair passive before next failover |
| Partition full (`/storage/log`) | vCenter services may crash or stop logging | Free space; rotate/archive logs |

---

## Key Logs

| Component | Log Path |
|---|---|
| vpxd (core service) | `/var/log/vmware/vpxd/vpxd.log` |
| vSphere Client | `/var/log/vmware/vsphere-ui/logs/vsphere_client_virgo.log` |
| SSO / identity (STS) | `/var/log/vmware/sso/vmware-identity-sts.log` |
| SSO admin server | `/var/log/vmware/sso/ssoAdminServer.log` |
| VAMI | `/var/log/vmware/applmgmt/applmgmt.log` |
| Upgrade / patch | `/var/log/vmware/applmgmt/software-packages.log` |
| Certificate manager | `/var/log/vmware/vmcad/certificate-manager.log` |
| Postgres DB | `/var/log/vmware/vpostgres/postgresql-*.log` |

---

## Useful Commands

```bash
# Service status
service-control --status --all

# Disk usage
df -h

# VECS certificate store — check expiry
/usr/lib/vmware-vmafd/bin/vecs-cli entry list --store MACHINE_SSL_CERT --text | grep -E "Alias|Not After"

# SSO domain info
/usr/lib/vmware-vmafd/bin/vmafd-cli get-domain-name --server-name localhost

# System resource usage
top
vmstat 1 5

# Network — open listening ports
ss -tlnp

# Photon OS version
cat /etc/photon-release
```

---

## Database Operations

```bash
# Connect to embedded PostgreSQL
/opt/vmware/vpostgres/current/bin/psql -U postgres -d VCDB

# Inside psql
\dt                                          # list tables
SELECT pg_size_pretty(pg_database_size('VCDB'));  # check DB size
SELECT COUNT(*) FROM vc_event;               # verify DB is intact
\q
```

Do not modify the vCenter database directly unless directed by VMware Support.

---

## REST API Quick Reference

```bash
CA=/path/to/vcenter-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Authenticate
TOKEN=$(curl -s --cacert "$CA" -u administrator@vsphere.local \
    -X POST https://vcenter.example.local/api/session | tr -d '"')

# Host inventory
curl -s --cacert "$CA" -H "vmware-api-session-id: $TOKEN" \
    "https://vcenter.example.local/api/vcenter/host" | python3 -m json.tool

# VM inventory
curl -s --cacert "$CA" -H "vmware-api-session-id: $TOKEN" \
    "https://vcenter.example.local/api/vcenter/vm" | python3 -m json.tool

# Appliance system health (returns green / yellow / orange / red / gray)
curl -s --cacert "$CA" -H "vmware-api-session-id: $TOKEN" \
    "https://vcenter.example.local/api/appliance/health/system"

# Delete session
curl -s --cacert "$CA" -H "vmware-api-session-id: $TOKEN" \
    -X DELETE https://vcenter.example.local/api/session
```


```text title="Expected output"
Output varies by environment and build; see https://developer.broadcom.com/xapis/vsphere-automation-api/latest/api/appliance/health/system/get/ (health returns a single HealthLevel string) and https://developer.broadcom.com/xapis/vsphere-automation-api/latest/api/session/post/ (session token).
```


!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

Swagger UI: `https://<vcenter>/apiexplorer`

---

## Sign In with an External Provider

vCenter can leave the sign-in to another system: AD FS (since 7.0), Okta (8.0 U1), Microsoft Entra ID (8.0 U2) or PingFederate (8.0 U3). In 9.0 this is the preferred way ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/vsphere-authentication/vsphere-authentication-with-vcenter-single-sign-on/understanding-vcenter-server-identity-provider-federation.html)). Example with AD FS:

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor Admin
participant "vSphere Client" as UI
participant "vCenter SSO\n(STSD)" as SSO
participant "AD FS / IdP\n(OIDC)" as IDP
participant "Active Directory" as AD

Admin -> UI: Open https://vcenter/ui
UI -> SSO: GET /ui — unauthenticated
SSO --> UI: Redirect → IdP authorization endpoint
UI -> IDP: Authorization request (OIDC code flow)
IDP --> Admin: IdP login page
Admin -> IDP: Credentials (AD UPN format)
IDP -> AD: Kerberos / LDAP credential validation
AD --> IDP: Auth OK + group membership
IDP --> UI: Authorization code
UI -> SSO: Exchange code → SSO token
SSO -> IDP: Token introspection / JWKS verification
IDP --> SSO: ID token claims (UPN, groups)
SSO --> UI: vCenter session established
UI --> Admin: vSphere Client dashboard (roles from group mapping)
@enduml
```

## See also

- [vCenter — Design Standards](../design-standards/)
- [vCenter — Deploy](../../deploy/)
- [vCenter — Integrations](../integrations/)
