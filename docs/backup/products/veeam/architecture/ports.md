---
tags:
  - veeam
  - networking
  - firewall
  - ports
  - backup
description: "Firewall port reference for Veeam Backup & Replication. Covers VBR server, backup proxies, repositories, VMware infrastructure access, guest processing..."
---
# Veeam — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for Veeam Backup & Replication. Covers VBR server, backup proxies, repositories, VMware infrastructure access, guest processing, and Veeam ONE monitoring.

*Applies to: Veeam Backup & Replication v13 (13.1.2) · VBR 12.3 (legacy)*
</div>
![Veeam — Ports and Network Requirements](../../../../assets/backup-veeam-architecture-ports.svg)

## Before you begin

- Sources: Veeam Help Center "Ports" for v13 (https://helpcenter.veeam.com/docs/vbr/userguide/used_ports.html) and the v12 archive (https://helpcenter.veeam.com/archive/backup/120/vsphere/used_ports.html). Check the page for your exact build before writing firewall rules.
- Veeam Data Mover traffic uses TCP 6162, with TCP 2500–3300 used for failover if 6162 is unavailable (v13). Open this between backup server, proxies, repositories, gateway and mount servers.
- In v13 the backup server consolidates console, Web UI and REST traffic on TCP 443 (reverse proxy). v12 Windows backup servers use TCP 9392 + 9420 for the console and TCP 9419 for REST.
- Guest processing uses 445/135 or 6173 (non-persistent components) or 6160/11731 (persistent agent components) for Windows guests, and 22 for Linux guests.
- On Windows-based components, Veeam creates Windows Firewall rules automatically; third-party firewalls need manual rules.

---

## Inbound — Clients to Backup Server

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 443 | TCP | Web UI / Host Management console PC, VBR console, mount server, Veeam Infrastructure Appliance, REST clients | Backup server (v13); REST API also listens on 443 in v13 |
| 10443 | TCP | Web UI / Host Management console PC | Veeam Software Appliance only |
| 9419 | TCP | REST clients | v13: Swagger, and REST backward compatibility. v12: default REST API port |
| 9420 | TCP | VBR console | v13 Windows backup server: console automatic update (12.3.2 P1 and later) |
| 9392 | TCP | VBR console | v12 only: console to backup server (together with 9420) |

---

## Backup Server to Backup Proxy / Repository

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 6162, 2500–3300 | TCP | Backup proxy, repository, gateway, mount server | Backup server | Veeam Data Mover (2500–3300 is failover) |
| 6160 | TCP | Backup server | Proxy / repository (Windows and Linux) | Veeam Installer Service |
| 445, 137, 139 | TCP | Backup server | Windows proxy / repository | Component deployment (not needed if the Veeam Deployment Kit is installed; 137/139 only for SMB 1.0) |
| 22 | TCP | Backup server | Linux proxy / repository | SSH (not needed when the role runs on a Veeam Infrastructure Appliance) |
| 6162, 2500–3300 | TCP | Backup server | Linux repository | Veeam Data Mover |

---

## Backup Proxy to VMware Infrastructure

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 443 | TCP | Backup proxy | vCenter Server | vCenter connection (can be customized in vCenter) |
| 902 | TCP | Backup proxy | ESXi hosts | ESXi data transfer (not required for VMware Cloud on AWS) |
| 443 | TCP | Backup proxy / backup server | ESXi hosts | Not required if a vCenter connection is used |

---

## Backup Proxy to Backup Repository (Data Transfer)

| Port | Protocol | Between | Purpose |
|---|---|---|---|
| 6162, 2500–3300 | TCP | Proxy → repository | Veeam Data Mover (2500–3300 is failover) |
| 6162, 2500–3300 | TCP | Mount server (vPower NFS) → repository | Instant Recovery, SureBackup, Linux file-level recovery |

---

## Guest Processing (Application-Aware)

### Windows Guest VMs

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 445, 135 | TCP | Guest interaction proxy | Guest VM | Non-persistent runtime components (not needed in networkless mode) |
| 6173 | TCP | Guest interaction proxy | Guest VM | Non-persistent runtime components (not needed in networkless mode) |
| 6160, 11731 | TCP | Guest interaction proxy | Guest VM | Persistent agent components (11731 is failover) |
| 6173 | TCP | Guest interaction proxy | Guest VM | Persistent agent components |

### Linux Guest VMs

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 22 | TCP | Guest interaction proxy | Guest VM | Non-persistent runtime components (not needed in networkless mode) |
| 22, 2500–3300 | TCP | Backup server | Guest VM | Persistent agent components |
| 6160, 6162 | TCP | Guest interaction proxy | Guest VM | Persistent agent components (6162 if used as control channel instead of SSH) |

---

## Scale-Out Backup Repository (SOBR) — Object Storage (Capacity Tier)

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 443 | TCP | Gateway server / backup server | S3-compatible endpoint or Azure Blob | Object storage offload |

---

## Veeam ONE Monitoring

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 2741, 2805 | TCP | Backup server | Veeam ONE Server | Required for Veeam ONE only |
| 1239 | TCP | Backup server | Veeam ONE Web Services Server | Required for Veeam ONE only |

For ports used by the Veeam ONE server itself, see the Veeam ONE deployment guide.

---

## Enterprise Manager

Source: https://helpcenter.veeam.com/docs/vbr/em/used_ports.html?ver=13

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 9080 | TCP | Admin workstations | Enterprise Manager | Web UI (HTTP) |
| 9443 | TCP | Admin workstations | Enterprise Manager | Web UI (HTTPS) |
| 443 | TCP | Enterprise Manager | v13 backup server | Initial connection, Identity Service, data collection |
| 9392, 9405 | TCP | Enterprise Manager | v12 Windows backup server | Initial connection (9392) and certificate-based data collection (9405) |

---

## Outbound — Veeam to External Services

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 443 | TCP | vbr.butler.veeam.com | License updates (13.1+: also update rollout) |
| 443 | TCP | download2.veeam.com | Product and security updates (Windows backup server) |
| 443 | TCP | S3/Azure/cloud endpoints | Object storage targets (if configured) |
| 25 / 587 | TCP | SMTP relay | Email notifications (587 when SSL is enabled) |

---

## Firewall Zone Summary

| From | To | Ports | Notes |
|---|---|---|---|
| Admin consoles / REST clients | Backup server | 443 (v13); 9392, 9420, 9419 (v12) | Console, Web UI, REST |
| Backup server | Backup proxy / repository | 6160, 6162, 2500–3300, 445 (Windows) or 22 (Linux) | Deployment and data mover |
| Backup proxy | vCenter | 443 | vCenter connection |
| Backup proxy | ESXi hosts | 902 | Data transfer |
| Proxy | Repository | 6162, 2500–3300 | Data mover |
| Guest interaction proxy | Windows guest VMs | 445, 135, 6173 or 6160, 11731 | Application-aware processing |
| Guest interaction proxy | Linux guest VMs | 22 | Guest processing |
| Gateway / backup server | S3 endpoint | 443 | Object storage / capacity tier |
| Backup server | Veeam ONE | 2741, 2805, 1239 | Veeam ONE integration |

---

## Verify

```bash
# These reachability checks use the system's trusted CAs. For a server with an internal CA, add --cacert <ca-file>. Never skip the check with -k
# From admin workstation — test VBR REST API reachability (v13: port 443; v12: port 9419)
# Unauthenticated request: a 401 response proves the REST service is reachable
curl -s -o /dev/null -w "%{http_code}" https://<vbr-server>/api/v1/serverInfo

# From proxy — test vCenter API port
nc -zv <vcenter-fqdn> 443

# From proxy — test ESXi data transfer port
nc -zv <esxi-ip> 902
```

```text title="Expected output"
401
Output of nc varies by platform. The 401 code is the documented response
for a request without an authorization header; see
https://helpcenter.veeam.com/references/vbr/13/rest/1.3-rev2/tag/Service
```

```powershell
# From VBR Server — test Installer Service port on a proxy
Test-NetConnection -ComputerName <proxy-hostname> -Port 6160

# From proxy — test repository data mover port
Test-NetConnection -ComputerName <repo-server> -Port 6162

# From guest interaction proxy — test persistent guest agent port (Windows guest)
Test-NetConnection -ComputerName <vm-ip> -Port 6160
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `TcpTestSucceeded : False` | Verify firewall rules allow the source IP to reach the destination port, and confirm the service is running on the target host with `Get-NetTCPConnection -LocalPort <port>`. |
    | `nc: getaddrinfo: Name or service not known` | Ensure the FQDN or IP address is correct and resolvable from the proxy server by testing with `nslookup <hostname>` first. |
---

## See also

- [Veeam — Architecture](../how-it-works/)
- [Veeam — Deploy](../../deploy/)
- [Veeam — Operations](../../operations/)
- [Veeam — Troubleshooting](../../troubleshooting/)
