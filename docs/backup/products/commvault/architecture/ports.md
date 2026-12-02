---
tags:
  - commvault
  - networking
  - firewall
  - ports
  - backup
description: "Firewall port reference for Commvault Complete Backup & Recovery. Covers CommServe, Media Agents, IntelliSnap, VSA proxy for VMware, and client data..."
---
# Commvault — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for Commvault Complete Backup & Recovery. Covers CommServe, Media Agents, IntelliSnap, VSA proxy for VMware, and client data transfer paths.

*Applies to: Commvault 11.44 LTS / 11.46 Innovation / Commvault Cloud*
</div>
![Commvault — Ports and Network Requirements](../../../../assets/backup-commvault-architecture-ports.svg)

## Before you begin

- All Commvault network communication is TCP-based ([Required Ports](https://documentation.commvault.com/v11/commcell-console/port_requirements_for_commvault.html))
- TCP 8400 is the default Commvault Communications Service (CVD/GxCVD) port on every machine; it must be open on MediaAgents for faster data traffic
- TCP 8403 is the Commvault firewall tunnel port (GxFWD, CVD port + 3); it carries all data and control traffic when a firewall or NAT sits in between and must be open bidirectionally ([TCP Ports Used for Services](https://documentation.commvault.com/11.44/commcell-console/tcp_ports_used_for_services.html))
- TCP 8401 is the Server Event Manager (GxEvMgrS) port on the CommServe, used by the CommCell Console
- Without firewall restrictions, jobs also use dynamic ports from the OS dynamic range (GxCVD uses free ports between 49152 and 65535)
- The VSA access node needs 443 (web service) and 902 to vCenter and ESXi hosts

---

## Inbound — Admin Access to CommServe / Command Center

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 443 | TCP | Admin browsers | Command Center (HTTPS) |
| 80 | TCP | Admin browsers | Command Center (HTTP) |
| 8401 | TCP | CommCell Console (Java) | Administering the CommServe with the CommCell Console |
| 8400 | TCP | Commvault components | Default CVD port |
| 27017 | TCP | Web Server | MongoDB cache for Command Center pages (CommServe, Web Server) |
| 22 | TCP | Jump hosts | SSH — CommServe and Media Agent Linux appliance access |

---

## CommServe to Media Agents

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 8400 | TCP | CommServe | Media Agent | Default CVD port — job control and faster data traffic |
| 8403 | TCP | CommServe | Media Agent | Tunnel port (GxFWD) — all data and control traffic through firewalls |
| 49152–65535 | TCP | CommServe | Media Agent | OS dynamic port range used by GxCVD during jobs (no firewall restrictions) |

---

## CommServe to Clients (Push Install / Job Control)

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 8400 | TCP | CommServe | Client (Windows/Linux) | Default CVD port — job control |
| 8403 | TCP | CommServe | Client | Tunnel port — data and control traffic through firewalls |
| 135 | TCP | CommServe | Windows clients | DCOM (Windows push install, new clients) |
| 445 | TCP | CommServe | Windows clients | SMB (Windows push install, new clients) |
| 22 | TCP | CommServe | Linux clients | SSH (UNIX/Linux push install) |

Push-install ports are from [Prerequisites for Installations Using the CommCell Console](https://documentation.commvault.com/11.46/commcell-console/prerequisites_for_installations_using_commcell_console.html).

---

## Client to Media Agent (Backup Data Transfer)

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 8400 | TCP | Client | CommServe | Job registration and control |
| 8400 | TCP | Client | Media Agent | Default CVD port — backup data (no firewall) |
| 8403 | TCP | Client | Media Agent | Tunnel port — backup data through a firewall |

---

## VSA Proxy for VMware

The Virtual Server Agent (VSA) access node acts as the backup proxy for VM-level backups.

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 443 | TCP | VSA access node | vCenter Server / ESXi | Web service — data transfer and metadata operations |
| 902 | TCP | VSA access node | vCenter Server / ESXi | TCP/IP — data transfer and metadata operations |
| 8400 | TCP | VSA access node | CommServe | Default CVD port — job control |
| 8403 | TCP | VSA access node | Media Agent | Tunnel port — data through a firewall |
| 111, 2049, 2050 | TCP | Database server or hypervisor | Media Agent (3DFS) | Live mount and live restore for VSA |

---

## Media Agent to Backup Repository / Tape / Cloud

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 445 | TCP | Media Agent | Windows file share (SMB path) | SMB-based disk library |
| 2049 | TCP | Media Agent | NFS server | NFS-based disk library |
| 443 | TCP | Media Agent | Cloud library (S3, Azure, GCP) | Object storage cloud library |
| 8400 | TCP | Media Agent | Another Media Agent | MA-to-MA data copy (dedup, replication) |

---

## IntelliSnap — Array Integration

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 443 | TCP | CommServe / MA | NetApp ONTAP mgmt LIF | IntelliSnap — ONTAP REST API for snapshot operations |
| 443 | TCP | CommServe / MA | Pure FlashArray mgmt IP | IntelliSnap — Pure REST API for snapshot |
| 443 | TCP | CommServe / MA | Dell Unity / PowerStore mgmt IP | IntelliSnap — Dell REST API for snapshot |

---

## Commvault SQL Server (CommServe Database)

| Port | Protocol | Between | Purpose |
|---|---|---|---|
| 1433 (TCP), 1434 (UDP) | TCP/UDP | Web Server, Workflow Engine → CommServe | Direct database access |

---

## Firewall Zone Summary

| From | To | Ports | Notes |
|---|---|---|---|
| Admin browsers | Command Center | 80, 443 | Web UI |
| CommCell Console | CommServe | 8401 | Java console |
| CommServe | Media Agents | 8400, 8403 | Job control and data |
| CommServe | Windows clients | 8400, 8403, 135, 445 | Push install and job control |
| CommServe | Linux clients | 8400, 8403, 22 | Push install and job control |
| Clients | Media Agent | 8400, 8403 | Data transfer (8403 when tunnelled) |
| VSA access node | vCenter / ESXi | 443, 902 | Data transfer and metadata |
| Media Agent | Cloud/NAS library | 443, 445, 2049 | Repository access |

---

## Verify

```bash
# These reachability checks use the system's trusted CAs. For a server with an internal CA, add --cacert <ca-file>. Never skip the check with -k
# From admin workstation — test Command Center
curl -s -o /dev/null -w "%{http_code}" https://<commserve-ip>/commandcenter/

# From CommServe — test Media Agent reachability
nc -zv <media-agent-ip> 8400
nc -zv <media-agent-ip> 8403

# From VSA Proxy — test vCenter API
nc -zv <vcenter-ip> 443

# From VSA Proxy — test ESXi agent port
nc -zv <esxi-ip> 902

# From a Linux client — test CommServe port
nc -zv <commserve-ip> 8400

# From Media Agent — test S3 cloud library
curl -s -o /dev/null -w "%{http_code}" https://s3.amazonaws.com/
```


```text title="Expected output"
Output varies: curl prints the HTTP status code of the Command Center page, and
nc -zv reports whether each TCP connection succeeded or was refused.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Connection to <ip> port <port> (tcp) failed: Connection refused` | Verify the target service is running and listening on that port using `netstat -tlnp | grep <port>` on the remote host. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `nc: getaddrinfo: Name or service not known` | Ensure the hostname or IP address is correct and resolvable; test with `ping <commserve-ip>` first to confirm network connectivity. |
---

## See also

- [Commvault — Architecture](../how-it-works/)
- [Commvault — Deploy](../../deploy/)
- [Commvault — Operations](../../operations/)
- [Veeam — Ports](../../veeam/architecture/ports.md)
- [vCenter — Ports](../../../../virtualization/vmware/products/vcenter/architecture/ports.md)
