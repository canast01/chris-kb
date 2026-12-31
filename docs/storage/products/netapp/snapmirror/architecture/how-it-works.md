---
tags:
  - architecture
  - netapp
description: "How SnapMirror types, policies, snapshots and network connections work."
---
# SnapMirror — How It Works

<div class="kb-summary">
How SnapMirror types, policies, snapshots and network connections work.

*Applies to: SnapMirror*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
src: "Source volume"
base: "First copy (baseline)\nall data the policy selects"
upd: "Later updates\nonly the changes"
dst: "Destination volume\nread-only"
brk: "Break\nmakes the copy writable"
src -> base -> dst
src -> upd: "needs a shared\nsnapshot"
upd -> dst
dst -> brk: "failover"
```

## Overview

SnapMirror copies ONTAP data to another volume or storage VM (SVM). It usually copies to
another cluster. Run most commands on the **destination**. A few, such as `release`, run on
the source.

## Replication Types

| Type | What it does |
|---|---|
| Asynchronous | Copies snapshots on a schedule. Your RPO depends on the schedule and transfer time |
| Synchronous | Has zero RPO **only while it's `InSync`**. If replication fails, `Sync` lets clients keep writing to the source. `StrictSync` blocks client access to the source |
| Active sync (SM-BC before 9.15.1) | Protects consistency groups and can fail over automatically. NAS support starts in ONTAP 9.19.1 |
| Vault | Keeps selected snapshots, often for longer than the source. **It isn't a failover copy** |

Async and synchronous volume relationships, including vaults, use type `XDP`. The policy
sets the behavior: `Sync` and `StrictSync` are **policies**, not types. ONTAP 9.12.1 and
later don't support type `DP` **relationships**. Destination **volumes** are still created
as type `DP`.

## How async replication works

1. The first copy (the baseline) sends all the data the policy selects.
2. Later updates send changes, using a snapshot that **both volumes share**.
3. If they no longer share a snapshot, updates and resyncs fail.

The policy decides which snapshots are copied and kept. Don't delete the ones SnapMirror
needs.

## Connectivity

Peer the clusters before you peer the SVMs. Each node needs an intercluster LIF. See
[Ports](../ports/).

- **Synchronous:** latency must be 10 ms or less.
- **Active sync:** round-trip time must be **less than 10 ms**. It also needs a Mediator.

## Failover and failback

A break makes a mirror writable. A resync can delete newer data, so the order of the steps
matters. Use the [failover and failback steps](../../operations/procedures/#failover-procedure).

## SVM-Level Replication

SVM replication copies volumes and some SVM settings. The `-identity-preserve` setting
affects which settings are copied, so **don't assume every LIF, share or user is**. If it's
`true`, don't run both SVMs at the same time. See
[SVM disaster recovery](../../operations/procedures/#svm-disaster-recovery).

Sources: [synchronous](https://docs.netapp.com/us-en/ontap/data-protection/snapmirror-synchronous-disaster-recovery-basics-concept.html),
[active sync](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/prerequisites-reference.html),
[create a relationship](https://docs.netapp.com/us-en/ontap-cli/snapmirror-create.html)

---

## See also

- [Policies and Layouts](../policies-and-topologies/)
- [Snapmirror — Design Standards](../design-standards/)
- [Snapmirror — Integrations](../integrations/)
- [Snapmirror — Deploy](../../deploy/)
