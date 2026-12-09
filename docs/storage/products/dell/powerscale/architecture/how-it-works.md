---
tags:
  - architecture
  - dell
description: "How Dell PowerScale OneFS works: scale-out nodes, the /ifs namespace, requested protection (N+2:1), SmartConnect, access zones and data services, from Dell's OneFS 9.13 guide."
---
# PowerScale — How It Works

<div class="kb-summary">
How Dell PowerScale works, based on Dell's OneFS 9.13 CLI Administration Guide: every node runs OneFS and serves the single /ifs namespace, data is protected across nodes at a requested protection level such as N+2:1, SmartConnect spreads clients over node IPs, and SyncIQ, SnapshotIQ, SmartQuotas, SmartPools and CloudPools add data services.

*Applies to: PowerScale (Isilon) 9.x*
</div>

![PowerScale — How It Works](../../../../../assets/storage-dell-powerscale-architecture-how-it-works.svg)

## Overview

<!-- b1-ps -->
Facts here come from Dell's **PowerScale OneFS 9.13 CLI Administration Guide**. PowerScale (formerly Isilon) is a
scale-out NAS cluster. Each node runs **OneFS**, and adding a node adds disk, cache, CPU, memory and network capacity.
All data lives in one file system, `/ifs`, served by every node.

```mermaid
flowchart LR
    C["NFS / SMB / S3<br/>clients"] -->|"DNS lookup"| SC["SmartConnect<br/>zone"]
    SC -->|"node IP from<br/>the pool"| N["Any node<br/>running OneFS"]
    N --> F["/ifs file system<br/>across all nodes"]
    F -->|"SyncIQ policy<br/>(scheduled)"| T["Target cluster"]
```

## Cluster Size

| Nodes | Minimum cluster |
|---|---|
| F200, F210, F600, F710, F900 | Three nodes |
| Generation 6, PowerScale Archive and Hybrid | Four nodes |

Clusters grow one node at a time, up to 252 nodes. A node pool needs at least three compatible nodes.

## Data Protection

OneFS protects data across drives and nodes. It sets a **suggested protection** level on each storage pool. Dell's
example: N+2:1 means two drives or one node can fail without data loss. Dell recommends at least the suggested level,
and you can request more for critical data. Check pools with `isi storagepool list` and `isi storagepool health`.

Removing a node or drive safely uses **smartfail**, which moves its data to the rest of the cluster first.

## Client Access

- **SmartConnect** answers DNS queries for a zone name with node IP addresses from an IP pool, spreading clients
  across nodes. Pools are set with `isi network pools modify`.
- **Access zones** separate clients, authentication providers and paths. Each zone has its own providers.
- Protocols include NFS, SMB, S3, HDFS and FTP.

## Data Services

| Service | What it does |
|---|---|
| SnapshotIQ | Point-in-time snapshots, under `/ifs/.snapshot` |
| SyncIQ | Asynchronous replication to another cluster |
| SmartQuotas | Directory, user and group quotas with advisory, soft and hard thresholds |
| SmartPools | Policy-based placement of files across node pools and tiers |
| CloudPools | Archives data to cloud storage, built on SmartPools policies |
| SmartDedupe | Deduplication |

Several of these need licenses: check with `isi license list`.

## Key Read-Only Commands

```text
isi status
isi storagepool list
isi network pools list
isi zone zones list
isi sync policies list
isi license list
```

See the [CLI reference](../operations/cli-reference.md) for more.

---

## See also

- [Powerscale — Design Standards](../design-standards/)
- [Powerscale — Integrations](../integrations/)
- [Powerscale — Deploy](../../deploy/)
