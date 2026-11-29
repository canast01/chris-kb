---
tags:
  - learning-path
  - netapp
description: "Recommended reading order for NetApp SnapMirror. Follow these stages in order to build a complete mental model before working with it in production."
---
# NetApp SnapMirror — Learning Path

<div class="kb-summary">
Recommended reading order for NetApp SnapMirror. Follow these stages in order to build a complete mental model before working with it in production.

*Applies to: SnapMirror*
</div>

```d2
direction: right

S1: "Architecture" {shape: rectangle}
S2: "Deploy" {shape: rectangle}
S3: "Operations" {shape: rectangle}
S4: "Security" {shape: rectangle}
S5: "Troubleshoot" {shape: rectangle}

S1 -> S2
S2 -> S3
S3 -> S4
S4 -> S5
```

## Stage 1 — Architecture

**Goal**: Understand the SnapMirror relationship model, transfer mechanics, and how policies change what an XDP relationship does, before configuring any replication.

**Read in this order**:

- [How It Works](../architecture/how-it-works/) — replication types, policies, schedules, common snapshots, first copies and updates
- [Design Standards](../architecture/design-standards/) — Peering prerequisites, intercluster LIF placement, RPO/RTO mapping to SnapMirror policies, fan-out and cascade topologies
- [Integrations](../architecture/integrations/) — SnapCenter, SVM recovery, active sync, cloud storage and the REST API

**Why first**: SnapMirror relationships depend on cluster-peer and SVM-peer trust established at design time; understanding these before deployment prevents common misconfiguration.

---

## Stage 2 — Deployment

**Goal**: Initialize SnapMirror relationships correctly and validate baseline transfer completion.

**Read**:

- [Install & Upgrade](../operations/install-upgrade/) — version, relationship type and active sync checks before an ONTAP upgrade
- [Deploy](../deploy/) — cluster and SVM peering, then creating, initializing and testing a relationship

**Why second**: Replication between clusters needs working peer connections and intercluster LIFs.

---

## Stage 3 — Operations

**Goal**: Manage the full SnapMirror relationship lifecycle — update, resync, break, reverse resync — and monitor replication lag.

**Read in this order**:

- [Health Checks](../operations/health-checks/) — Run the routine first on every shift; check relationship state, last transfer time, lag duration, and transfer errors
- [CLI Reference](../operations/cli-reference/) — common commands, which cluster to run them on, and their risks
- [Procedures](../operations/procedures/) — failover, failback, test failover and deletion steps
- [Backup & Restore](../operations/backup-restore/) — restore files with a clone, or a full volume with `snapmirror restore`
- [Scripts](../operations/scripts/) — a read-only check for health, lag and missing relationships

---

## Stage 4 — Security

**Goal**: Secure replication traffic and enforce access controls on replication management.

**Read**:

- [Access Control](../security/access-control/) — Restricting `snapmirror` command set to dedicated replication accounts; SVM-scoped vs cluster-level permissions
- [Authentication](../security/authentication/) — cluster peer passphrases, automation accounts and Mediator sign-in
- [Encryption](../security/encryption/) — encryption on cluster peer connections, and links for volume encryption
- [Hardening](../security/hardening/) — Restrict peering to known intercluster IPs, audit relationship changes, alert on unexpected break or resync

---

## Stage 5 — Troubleshooting

**Goal**: Diagnose stalled transfers, broken relationships, and failed failover operations.

**Read**:

- [Common Issues](../troubleshooting/common-issues/) — Transfer stuck in progress, relationship in broken-off state, lag exceeding RPO threshold, initialize failure on large volumes
- [Diagnostics](../troubleshooting/diagnostics/) — read-only checks for relationships, peers, network, events and the Mediator
- [Escalation](../troubleshooting/escalation/) — NetApp support case for persistent transfer errors, AutoSupport bundle from both source and destination cluster

**Why last**: Troubleshooting SnapMirror failures requires knowing the expected relationship state and transfer sequence — both covered in earlier stages.

---

## See also

- [Snapmirror — Deploy](../../deploy/)
