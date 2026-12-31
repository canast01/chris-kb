---
tags:
  - architecture
  - san
description: "How It Works reference covering Overview, Deployment Topology, Supported Hardware, Network Requirements, VM Sizing and 2 more sections."
---
# SANnav — How It Works

<div class="kb-summary">
How It Works reference covering Overview, Deployment Topology, Supported Hardware, Network Requirements, VM Sizing and 2 more sections.

*Applies to: Brocade FOS 9.x*
</div>

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

participant "Brocade\nFabric Switch" as SW
participant "SANnav\nManagement Portal" as SNV
participant "Analytics\nEngine" as ANA
participant "Alert\nService" as ALT
actor "SAN Admin" as ADM

== 1. Continuous monitoring & alerting ==
SW -> SNV: SNMP traps + REST telemetry
SNV -> ANA: Ingest metrics (IOPS / latency / errors)
ANA -> ANA: Baseline + anomaly detection
ANA -> ALT: Threshold breach
ALT -> ADM: Email / SNMP alert

== 2. Admin-initiated config change ==
ADM -> SNV: View topology map
SNV -> SW: REST config push (zoning / QoS)
SW --> SNV: Config applied
@enduml
```

## Overview

Brocade SANnav is a SAN management platform delivered in two variants:

- **SANnav Management Portal** — single-fabric or multi-fabric management for day-to-day operations: zoning, firmware management, MAPS policies, performance dashboards, inventory, and event management. Deployed as a standalone virtual appliance (OVA/ISO).
- **SANnav Global View** — aggregation layer for large environments with multiple portal instances. Provides a consolidated dashboard, cross-fabric health summary, and centralised alert aggregation.

## Deployment Topology

## Supported Hardware

SANnav 3.0.1 manages Gen 6, Gen 7 and Gen 8 switches, and a few Gen 5 extension models. Each one needs a minimum Fabric OS version, so check the table in the [release notes](https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes) before you upgrade. The switches and their ports are in the [model list](../../fabric-os/index.md#models).

## Network Requirements

| Communication | Protocol | Port | Direction |
|---|---|---|---|
| SANnav → switch | HTTPS | 443 | Outbound from SANnav |
| SANnav → switch | SNMP v3 | 161/UDP | Outbound from SANnav |
| Switch → SANnav | SNMP trap | 162/UDP | Inbound to SANnav |
| Browser → SANnav | HTTPS | 443 | Inbound to SANnav |
| SANnav → LDAP | LDAPS | 636 | Outbound from SANnav |
| Portal → Global View | HTTPS | 443 | Outbound from Portal |

## VM Sizing

SANnav is sized by switch **ports**, and not by switches. See [the sizes for version 3.0.1](index.md#size-of-the-management-portal-version-301).

## Internal Services

![Internal Services](../../../../assets/san-brocade-sannav-architecture-how-it-works-mermaid-svg.svg)

| Service | Role |
|---|---|
| Discovery engine | Continuous fabric topology polling via HTTPS/SNMP |
| Event engine | SNMP trap processing, alert evaluation, email/SNMP forwarding |
| MAPS analytics | MAPS policy violation monitoring and trending |
| SAN analytics | I/O performance data ingestion and visualisation |
| Image management | Firmware repository, staged upgrades |
| Zone manager | Zoning configuration push, alias management |
| Time-series DB | Performance metric retention (internal InfluxDB) |
| PostgreSQL | Configuration, inventory, user, and event data |

## Integrations

| System | Integration |
|---|---|
| VMware vCenter | Pulls host WWN data for end-to-end path visibility |
| ServiceNow / ticketing | Alert forwarding via email or webhook (HTTPS POST) |
| SIEM | Syslog forwarding from SANnav; SNMP trap forwarding |
| Active Directory / LDAP | User authentication and group-based role assignment |

---

## See also

- [Sannav — Design Standards](../design-standards/)
- [Sannav — Integrations](../integrations/)
- [Sannav — Deploy](../../deploy/)
