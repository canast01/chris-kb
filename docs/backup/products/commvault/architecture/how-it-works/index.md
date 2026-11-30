---
tags:
  - architecture
  - commvault
description: "How It Works reference covering Overview, Component Topology, MediaAgent and Deduplication, Storage Library Types, Port Requirements and 1 more sections."
---
# Commvault — How It Works

<div class="kb-summary">
How It Works reference covering Overview, Component Topology, MediaAgent and Deduplication, Storage Library Types, Port Requirements and 1 more sections.

*Applies to: Commvault 11.44 LTS / 11.46 Innovation*
</div>

## Overview

Commvault provides enterprise backup, recovery, replication, archive, and data protection management. The CommServe is the single command-and-control server — it holds the configuration database (SQL Server) mapping every backup job, client, and storage policy. MediaAgents perform data movement and host the Deduplication Database (DDB). Clients are the protected hosts (VMs, databases, filesystems).

## Component Topology

!!! warning "Diagram removed: don't use old copies"
    The diagram that was here had lost some of its labels or arrows, so it could be misleading. **Don't use saved or printed copies of it to plan or make changes.** Check the vendor's guide for your exact version instead.

MediaAgent best practices:
- Deploy one MediaAgent per site for local backups
- Place DDB on SSD-backed storage — IOPS are critical for large dedup pools
- DDB free space: maintain ≥ 20% free at all times
- Single DDB should not manage more than 60 TB of deduped data

## Storage Library Types

| Type | Use Case | Notes |
|---|---|---|
| Disk Library (Dedup) | Primary backup target | SSD recommended for DDB |
| Cloud Library (S3) | Long-term retention | AWS S3, Azure Blob, GCP |
| Tape Library | Offsite/archival | Via SAN-attached or NDMP |
| Hyperscale X | Integrated scale-out | CommVault managed hardware; minimum 3-node cluster |

## Port Requirements

| Source | Destination | Port | Purpose |
|---|---|---|---|
| Clients | CommServe | 8400 (8403 tunnel through firewalls) | Job requests |
| Clients | MediaAgent | 8400 (8403 tunnel through firewalls) | Data movement |
| CommServe | MediaAgent | 8400 (8403 tunnel through firewalls) | Job orchestration |
| CommCell Console | CommServe | 8401 | Java console |
| Browser (admin) | Command Center | 80, 443 | Web UI |

## Multi-Site Topology

![Multi-Site Topology](../../../../../assets/backup-commvault-architecture-how-it-works-mermaid-svg.svg)

---

## See also

- [Commvault — Design Standards](../design-standards/)
- [Commvault — Integrations](../integrations/)
- [Commvault — Deploy](../../deploy/)
