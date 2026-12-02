---
tags:
  - netbackup
  - networking
  - firewall
  - ports
  - backup
description: "Firewall port reference for Cohesity NetBackup. Covers the Primary Server (formerly Master), Media Servers, client VNETD communication, REST API..."
---
# NetBackup — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for Cohesity NetBackup (formerly Veritas NetBackup). Covers the Primary Server (formerly Master), Media Servers, client VNETD communication, REST API, OpsCenter, and VSA proxy for VMware.

*Applies to: NetBackup 11.x (ports checked against the 11.1 Network Ports Reference Guide)*
</div>
![NetBackup — Ports and Network Requirements](../../../../assets/backup-netbackup-architecture-ports.svg)

## Before you begin

- NetBackup components connect through port 1556 (VERITAS_PBX — Private Branch Exchange); vnetd (13724) is used only with the Resilient Network feature or back-level hosts ([default ports](https://docs.cohesity.com/docs/netbackup/11.1/80731497-171082245-0/v124789546-171082245))
- The web UI and REST API use NBWMC on 443 (13731 only for smart card authentication) — [web UI ports](https://docs.cohesity.com/docs/netbackup/11.1/80731497-171082245-0/v145994452-171082245)
- Clients must be able to reach the Primary Server and Media Server on 1556 for backup and restore operations
- For VMware backups, the backup host needs 443 to vCenter and 902 to ESXi hosts for HotAdd/NBD/NBDSSL transport ([VMware ports](https://docs.cohesity.com/docs/netbackup/11.1/80731497-171082245-0/v124789778-171082245))

---

## Inbound — Admin to NetBackup Primary Server

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 443 | TCP | Admin browsers | NetBackup Web Console UI (HTTPS) |
| 443 | TCP | REST API clients, automation | NetBackup REST API (NBWMC web service) |
| 1556 | TCP | Admin console (Java), NetBackup components | VERITAS_PBX — NetBackup communication (vnetd 13724 for Resilient Network) |
| 22 | TCP | Jump hosts | SSH — Primary Server OS access |

---

## Primary Server to Media Servers

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 1556 | TCP | Primary Server | Media Server | Job dispatch, device management, catalog queries |

---

## Primary Server to Clients

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 1556 | TCP | Primary Server | NetBackup Client | Job initiation, policy delivery, restore control |

---

## Client to Primary Server and Media Servers

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 1556 | TCP | NetBackup Client | Primary Server | Backup job reporting, restore requests |
| 1556 | TCP | NetBackup Client | Media Server | Data stream — client pushes backup data to media server |

---

## Media Server to NetBackup Storage (Disk Pools, OST, Tape)

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 2049, 2052, 111 (TCP); 111 (UDP) | TCP/UDP | Media Server | Dell Data Domain (DD Boost) | OST storage server: nfs, mountd, portmapper |
| 2051 | TCP | Media Server | Dell Data Domain | Optimized duplication (replication) |
| 443 | TCP | Media Server | Cloud storage (AWS S3, Azure Blob) | Cloud storage unit for backup copy or long-term retention |
| 2049 | TCP | Media Server | NFS-based disk library | NFS disk unit |
| 445 | TCP | Media Server | SMB-based disk library | SMB disk unit |

---

## VMware Backup — VSA (VADP Proxy)

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 443 | TCP | NetBackup Media Server / VADP proxy | vCenter Server | vCenter API — VADP, VM inventory, CBT, snapshot operations |
| 902 | TCP | NetBackup Media Server / VADP proxy | ESXi hosts | HotAdd / NBD / NBDSSL transport, and restores through an ESXi host |

---

## OpsCenter (Reporting and Management)

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 443 | TCP | Admin browsers | OpsCenter web console (HTTPS) |
| 1556 | TCP | OpsCenter Server | Primary Server | OpsCenter ↔ Primary Server operational data collection |

---

## NetBackup Auto Image Replication (AIR)

For cross-domain or cross-site backup image replication:

| Port | Protocol | Between | Purpose |
|---|---|---|---|
| 1556 | TCP | Between the source and target NetBackup domains | AIR — PBX |
| 10082, 10102 | TCP | Between the source and target MSDP servers | AIR optimized duplication — spoold and spad ([deduplication ports](https://docs.cohesity.com/docs/netbackup/11.1/80731497-171082245-0/v124789758-171082245)) |

---

## Outbound — NetBackup Primary / Media to External

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 443 | TCP | *.veritas.com, flex.flexnetoperations.com | License validation, ELA telemetry, APTARE IT Analytics |
| 25 | TCP | SMTP relay | Email job notifications |
| 514 | UDP/TCP | Syslog server | Log forwarding |
| 123 | UDP | NTP server | Time synchronisation |
| 389/636 | TCP | Active Directory DCs | LDAP/LDAPS — admin user authentication |

---

## Firewall Zone Summary

| From | To | Ports | Notes |
|---|---|---|---|
| Admin browsers | Primary Server | 443, 1556 | Web Console and operational port |
| Primary Server | Media Servers | 1556 | All inter-component traffic |
| Primary Server | Clients | 1556 | Job initiation |
| Clients | Primary / Media | 1556 | Data and status reporting |
| Media Server | VADP proxy | 443 (vCenter), 902 (ESXi) | VMware backup |
| Media Server | Data Domain | 2049, 2052, 111 (TCP/UDP), 2051 | OST / DD Boost and optimized duplication |
| Media Server | Cloud storage | 443 | Cloud storage unit |
| OpsCenter | Primary Server | 1556 | Reporting data |

---

## Verify

```bash
# These reachability checks use the system's trusted CAs. For a server with an internal CA, add --cacert <ca-file>. Never skip the check with -k
# From admin workstation — test the REST API (GET /ping needs no authentication)
curl -s -o /dev/null -w "%{http_code}" https://<primary-server>/netbackup/ping
# From client — test PBX port to Primary Server
nc -zv <primary-server> 1556
# From client — test PBX port to Media Server
nc -zv <media-server> 1556
# From Media Server — test vCenter port
nc -zv <vcenter-fqdn> 443
# From Media Server — test ESXi port
nc -zv <esxi-ip> 902
# From Media Server — test Data Domain mountd port
nc -zv <data-domain-ip> 2052
# From Primary Server CLI — test bpcd connectivity to a client
bptestbpcd -client <client-hostname>
```

```text title="Expected output"
Output varies by environment; see https://sort.veritas.com/public/documents/nbu/11.2/windowsandunix/productguides/html/getting-started/ and https://sort.veritas.com/public/documents/nbu/11.2/windowsandunix/productguides/html/gateway/ and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14667804-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Connection to <primary-server> 1556 port [tcp/*] failed: Connection refused` | Verify PBX (`pbx_exchange`) is running on the primary server with `bpps -x` and restart NetBackup services if needed. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    **`bptestbpcd` fails** — Confirm the client hostname resolves (`bpclntcmd -hn <client-hostname>`) and matches the name in the NetBackup configuration.
---

## See also

- [NetBackup — Architecture](../how-it-works/)
- [NetBackup — Deploy](../../deploy/)
- [NetBackup — Operations](../../operations/)
- [Veeam — Ports](../../veeam/architecture/ports.md)
- [Dell Data Domain — Ports](../../../../storage/products/dell/data-domain/architecture/ports.md)
