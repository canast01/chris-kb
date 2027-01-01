---
description: "Dell InsightIQ capacity: datastore space by monitored node count, the Simple OVA's 1.5 TB disk and NFS datastore requirements, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - dell
---
# Dell InsightIQ — Capacity

<div class="kb-summary">
Sizing the Dell InsightIQ 6.4 datastore from Dell's installation guide: space by number of monitored PowerScale nodes (assuming six months of history), the Simple OVA's 1.5 TB disk, and NFS datastore requirements.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## InsightIQ Scale Datastore

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_n: "Monitored nodes"
n_e: "Datastore estimate\n(six months)"
n_c: "Local disk\nor NFS export"
n_n -> n_e
n_e -> n_c
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system. Estimates assume six months of history.

| Monitored nodes | Static data (/usr + /var) | Dynamic data (local) | NFS export size | Local space with NFS |
|---|---|---|---|---|
| 0 to 32 | 100 GB | 250 GB | 250 GB | 200 GB |
| 32 to 252 | 100 GB | 500 GB | 500 GB | 200 GB |
| 252 to 504 | 100 GB | 1.0 TB | 1.0 TB | 200 GB |

Dell advises keeping `/var` and `/usr` on the root file system.

## InsightIQ Simple Datastore

The OVA has a 1.5 TB disk; thin provisioning is recommended. With an NFS datastore, Simple needs at least 500 GB of local
disk and a 1.5 TB export.

## NFS Datastore Requirements

Create the export before installing. It must be reachable from InsightIQ, allow read and write for all users, not
squash root, and allow mounting subdirectories. Dell recommends 10 Gb NICs.
