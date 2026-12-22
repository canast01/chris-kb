---
title: SAN
tags:
  - san
description: "SAN knowledge base covering Cisco MDS switches, DCNM, Nexus Dashboard, Brocade Fabric OS, and SANnav. Includes fabric architecture, zoning standards, ISL..."
---

# SAN

<div class="kb-summary">
SAN knowledge base covering Cisco MDS switches, DCNM, Nexus Dashboard, Brocade Fabric OS, and SANnav. Includes fabric architecture, zoning standards, ISL and port configuration, host connectivity, CLI references, health checks, and troubleshooting guides for Fibre Channel environments.
</div>

![SAN Fabric Landscape](../assets/san-landscape-overview.svg)

![SAN — Diagram](../assets/san-diagram.svg)

<div class="kb-grid kb-grid-2">
<a class="kb-card" href="cisco/"><strong>Cisco SAN</strong><span>MDS switches — architecture, standards, lifecycle, CLI, scripts, troubleshooting, and security.</span></a>
<a class="kb-card" href="brocade/"><strong>Brocade SAN</strong><span>Fabric OS switches — architecture, standards, lifecycle, CLI, scripts, troubleshooting, and security.</span></a>
</div>

## Key terms

| Term | Meaning |
|---|---|
| FC | Fibre Channel: a separate, fast network for block storage |
| HBA | Host bus adapter: the card that connects a server to the SAN |
| WWNN | World Wide Node Name: the 64-bit ID of the device itself |
| WWPN | World Wide Port Name: the 64-bit ID of one port, used in zoning |
| FLOGI | Fabric login: a port logs in to the fabric and gets an FC ID |
| NPIV | N_Port ID Virtualization: one HBA port presents several WWPNs |
| Zoning | Decides which ports can see each other |
| FSPF | Fabric Shortest Path First: finds the path between switches |
| ISL | Inter-Switch Link: the connection between two switches |
| VSAN | Virtual SAN (Cisco): a separate fabric on shared switches |
| IVR | Inter-VSAN Routing (Cisco): allows chosen traffic between VSANs |
| D-Port | Diagnostic port (Brocade): tests a link, its optics and its cable |
| MAPS | Monitoring and Alerting Policy Suite (Brocade): alerts when a limit is passed |
| SANnav | Brocade's SAN management software, which replaced Brocade Network Advisor (BNA) |
| DCNM | Data Center Network Manager: Cisco's older management software, now part of Nexus Dashboard |
