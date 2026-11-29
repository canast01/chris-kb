---
tags:
  - cisco
  - nexus-dashboard
  - san
  - networking
  - firewall
  - ports
description: "Firewall port reference for Cisco Nexus Dashboard (ND). Nexus Dashboard is the modern replacement for DCNM, providing multi-fabric management for NX-OS..."
---
# Cisco Nexus Dashboard — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for Cisco Nexus Dashboard (ND). Nexus Dashboard is the modern replacement for DCNM, providing multi-fabric management for NX-OS switches and MDS SANs via Nexus Dashboard Fabric Controller (NDFC).

*Applies to: Cisco Nexus Dashboard 3.x / NDFC 12.x*
</div>
![Cisco Nexus Dashboard — Ports and Network Requirements](../../../../assets/san-cisco-nexus-dashboard-architecture-ports.svg)

## Inbound — Admin to Nexus Dashboard

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 443 | TCP | Admin browsers | Nexus Dashboard web UI and REST API |
| 22 | TCP | Jump hosts | SSH — ND appliance OS access (rescue/diagnostic) |

## Nexus Dashboard to Managed Devices

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 22 | TCP | ND | NX-OS switches, MDS | SSH — device configuration and telemetry |
| 161 | UDP | ND | NX-OS switches, MDS | SNMP polling |
| 443 | TCP | ND | NX-API capable switches | NX-API REST |
| 830 | TCP | ND | Devices supporting NETCONF | NETCONF over SSH |

## Inbound — From Managed Devices to ND

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 162 | UDP | NX-OS / MDS switches | ND | SNMP traps |
| 9898 | TCP | Switches (streaming telemetry) | ND | gRPC telemetry ingestion |

## Nexus Dashboard Cluster (Node-to-Node)

| Port | Protocol | Between | Purpose |
|---|---|---|---|
| 443 | TCP | ND nodes | Inter-node API |
| 2379/2380 | TCP | ND nodes | etcd peer (consensus) |
| 8884 | TCP | ND nodes | Cluster keepalive |

## Firewall Zone Summary

| From | To | Ports | Notes |
|---|---|---|---|
| Admin clients | ND | 443 | UI and REST API |
| ND | Managed devices | 22, 161 UDP, 443 | Management |
| Devices | ND | 162 UDP, 9898 | Traps and streaming telemetry |
| ND nodes | ND nodes | 443, 2379, 2380 | Cluster internal |

## Verify

From another computer on the management network, check that the port is open:

```bash
nc -zv <address> 443
```

```text title="Expected output"
Output varies. See: https://man7.org/linux/man-pages/man1/ncat.1.html
```

For checks on a node, see Cisco's [troubleshooting guide](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html).

## See also

- [Cisco Nexus Dashboard — Architecture](../how-it-works/)
- [Cisco DCNM — Ports](../../cisco-dcnm/architecture/ports.md)
- [Cisco MDS — Ports](../../mds/architecture/ports.md)
