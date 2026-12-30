---
tags:
  - architecture
  - san
description: "Firewall ports for Nexus Dashboard 4.3.1 with MDS storage networks and LAN fabrics, and the extra IP addresses it needs."
---
# Cisco Nexus Dashboard — Ports

<div class="kb-summary">
Which ports to open in the firewall, and in which direction.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: right
u: "Admin"
n: "Nexus\nDashboard"
s: "MDS\nswitches"
x: "DNS, time,\nLDAP"
u -> n: "443, 22"
n -> s: "22, 161,\n443, 8443"
s -> n: "2162, 33000,\n8443"
n -> x: "53, 123,\n389, 636"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.


!!! warning "This isn't the full list"
    These are the ports that we could read in excerpts of Cisco's tables. **Before you write firewall rules, use [Cisco's full tables](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/deployment/43x/cisco-nexus-dashboard-deployment-guide-43x/m-prerequisites.html).** They have separate ones for SAN and LAN, and for the management and data networks.

*In* means towards Nexus Dashboard. *Out* means from it.

## SAN

| Port | Direction | Used for |
|---|---|---|
| 443 TCP | In and out | Web interface, API, other clusters, fabrics |
| 22 TCP | In and out | SSH and file copies |
| 8443 TCP | In and out | Performance data from MDS switches with NX-OS 9.x or later |
| 33000 TCP | In | SAN Insights data from the switches |
| 53 TCP and UDP | Out | DNS |
| 123 UDP | Out | Time |
| 389 and 636 TCP | Out | LDAP. Use 636, which is encrypted |
| ICMP | In and out | Ping to nodes, CIMC and gateway |

## SNMP and Mail

These come from the LAN table:

| Port | Direction | Used for |
|---|---|---|
| 161 TCP and UDP | Out | SNMP questions to the switches |
| **2162 UDP** | In | SNMP traps from the switches |
| 25 TCP | Out | Mail |

!!! warning "Traps go to port 2162, not 162"
    162 is the usual port, and an older version of this page said so. Check the port on your switches with `show snmp host`.

## Between the Nodes

| Port | Used for |
|---|---|
| 30012, 30021 and 30500–30600, TCP and UDP | The cluster itself |
| 9880 TCP | Encryption keys |
| 8884 TCP | Collecting support files |

Physical nodes must also reach the CIMC of every node on ports 22 and 443.

## LAN Fabrics Only

| Port | Direction | Used for |
|---|---|---|
| 50051 and 57500 TCP | In | Telemetry from the switches |
| 5640–5671 UDP | In | Details about network conversations |
| 2022 TCP | In | Support files from the fabric |

## Extra Addresses

Some functions need their own addresses, called **persistent IPs**. They can move to another node.

| Function | Addresses |
|---|---|
| SAN Insights | 1 with one node, 3 with three nodes |
| LAN telemetry | 1 with one node, 3 with three or more |
| Traps and syslog for LAN | 1 |
| New switches for LAN (POAP) | 1 |

Set them in **Admin > System Settings > General > External pools**.

## Test a Port

From a computer on the same network as the source:

```bash
nc -zv nd.example.com 443
```

`succeeded` or `open` means that something answers. This doesn't work for UDP ports such as 2162.

## See also

- [Deploy](../deploy/index.md)
- [Diagnostics](../troubleshooting/diagnostics.md)
- [Cisco MDS — Architecture](../../mds/architecture/index.md)
