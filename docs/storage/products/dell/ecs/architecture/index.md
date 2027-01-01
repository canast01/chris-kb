---
tags:
  - architecture
  - dell
description: "Scale-out software-defined object storage on commodity x86 nodes."
---
# Dell ECS — Architecture

<div class="kb-summary">
Scale-out software-defined object storage on commodity x86 nodes. Exposes S3, Swift, Atmos, and CAS APIs; protects data within a site using erasure coding; replicates geo-distributed across Virtual Data Centers linked in replication groups.

*Applies to: Dell ObjectScale (formerly ECS): ECS 3.8.x and ObjectScale 4.x (checked against the ECS 3.8.x Data Access Guide)*
</div>

![Dell ECS — Architecture — Diagram](../../../../../assets/storage-dell-ecs-architecture-diagram.svg)

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
c: "Clients: S3,\nSwift, Atmos"
l: "Load balancer"
1: "Node 1"
2: "Node 2"
3: "More nodes"
c -> l
l -> 1
l -> 2
l -> 3
```
![Dell ECS Architecture](../../../../../assets/ecs-architecture-overview.svg)

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>How it works, integrations, and design standards.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Integration with S3 clients, Hadoop, LDAP/AD, KMS, and backup tools.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>VDC sizing, replication group design, namespace and bucket configuration standards.</span></a>
</div>

## Erasure Coding Schemes

| EC Scheme | Data + Parity | Min Nodes | Tolerated Failures |
|---|---|---|---|
| 12+4 (default) | 12 + 4 | 16 | Up to 4 simultaneous node/disk failures |
| 10+2 | 10 + 2 | 12 | Up to 2 simultaneous failures |
| 4+2 (small cluster) | 4 + 2 | 6 | Up to 2 simultaneous failures |

## Scale-Out Object Storage Topology

