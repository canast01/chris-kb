---
tags:
  - architecture
  - netapp
description: "How It Works reference covering Overview, Component Topology, Connectivity, Key CLI Commands, Sizing and 1 more sections."
---
# Superna Eyeglass — How It Works

<div class="kb-summary">
How It Works reference covering Overview, Component Topology, Connectivity, Key CLI Commands, Sizing and 1 more sections.

*Applies to: Superna Eyeglass*
</div>
![Superna Eyeglass — How It Works](../../../../../assets/storage-netapp-superna-eyeglass-architecture-how-it-works.svg)

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

participant "ONTAP Source\n(primary SVM)" as SRC
participant "SnapMirror\nRelationship" as SM
participant "ONTAP Target\n(DR SVM)" as TGT
participant "Superna Eyeglass\n(DR orchestrator)" as EG
participant "AD / DNS" as AD
actor "Admin" as ADM

EG -> SM: Monitor replication lag
SM --> EG: Lag + relationship state
ADM -> EG: Initiate DR test / failover
EG -> SM: Quiesce source SVM
EG -> TGT: Break SnapMirror + mount volumes
EG -> AD: Update DNS CNAME to target
EG -> AD: Update CIFS shares + exports
AD --> EG: DNS propagated
EG --> ADM: Failover complete — clients reconnecting
@enduml
```

## Overview

Superna Eyeglass is a DR orchestration platform purpose-built for NetApp PowerScale (Isilon). It automates the share, quota, and DNS reconfiguration steps that previously required hours of manual work during a SyncIQ failover. Eyeglass continuously monitors DR readiness and scores it at 100% only when all shares, exports, quotas, and DNS zones are aligned between primary and DR clusters.

## Component Topology

!!! warning "Diagram removed: don't use old copies"
    The diagram that was here had lost some of its labels or arrows, so it could be misleading. **Don't use saved or printed copies of it to plan or make changes.** Check the vendor's guide for your exact version instead.

## Sizing

| Environment | Eyeglass VM Size |
|---|---|
| < 500 shares | 4 vCPU, 8 GB RAM |
| 500–2,000 shares | 8 vCPU, 16 GB RAM |
| > 2,000 shares | 8 vCPU, 32 GB RAM |

## RPO Tiers

| Data Tier | SyncIQ Schedule | RPO Target | Alert Threshold |
|---|---|---|---|
| Tier 1 (critical file services) | Continuous | < 15 minutes | > 10 minutes lag |
| Tier 2 (departmental shares) | Every 4 hours | < 4 hours | > 3.5 hours lag |
| Tier 3 (archival) | Daily | < 24 hours | > 20 hours lag |

---

## See also

- [Superna Eyeglass — Design Standards](../design-standards/)
- [Superna Eyeglass — Integrations](../integrations/)
- [Superna Eyeglass — Deploy](../../deploy/)
