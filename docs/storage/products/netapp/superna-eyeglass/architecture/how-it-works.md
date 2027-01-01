---
description: "How Superna Eyeglass works: configuration replication, DR readiness on the DR Dashboard, failover types and DR rehearsal, from Superna's 2.15.1 documentation."
tags:
  - architecture
  - dell
---
# Superna Eyeglass — How It Works

<div class="kb-summary">
How Superna Eyeglass Disaster Recovery Edition works: it inventories SyncIQ policies and their configuration on each PowerScale cluster, replicates share, export and quota settings, scores DR readiness, and runs failovers by SyncIQ policy, access zone, IP pool or DFS.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Configuration Sync

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system.

Eyeglass reads each cluster through the OneFS API with a service account. It keeps the SMB shares, NFS exports and
quotas that SyncIQ doesn't copy in step on the target cluster, so they're ready when you fail over.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_i: "Inventory clusters"
n_c: "Sync shares,\nexports, quotas"
n_r: "DR readiness\n(OK / Warning / Error)"
n_f: "Failover wizard"
n_i -> n_c
n_c -> n_r
n_r -> n_f
```

## DR Readiness

The **DR Dashboard** shows readiness as OK, Warning or Error. Superna's overview says it checks more than 30 conditions.
**Runbook Robot** runs a test failover every night on a non-production zone or policy set aside for it.

## Failover Types

| Type | What fails over | Notes from Superna's docs |
|---|---|---|
| DFS mode | Shares behind Microsoft DFS targets | No DNS, SPN or SmartConnect changes; recommended for SMB |
| Access zone | A whole access zone | Moves SmartConnect names (DNS dual delegation) and SPNs |
| IP pool | One pool within a zone | Finer-grained than a whole zone |
| SyncIQ policy | One policy | No SPN handling; suited to NFS with fewer than 30 hosts |

Access zone, IP pool and DFS failovers also support three-site setups. **DR Rehearsal Mode** lets you test without
disrupting production.

## Source

- [Superna DR overview](https://docs.superna.io/dellcyber/disasterrecovery/)
- [Failover guide](https://docs.superna.io/dellcyber/disasterrecovery/configuration/failover_guide/)

---

## See also

- [Superna Eyeglass — Design Standards](../design-standards/)
- [Superna Eyeglass — Integrations](../integrations/)
- [Superna Eyeglass — Deploy](../../deploy/)
