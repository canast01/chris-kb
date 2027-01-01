---
description: "FlashBlade architecture: file and object services, data VIPs, file systems, buckets and protection, from Everpure's public documentation."
tags:
  - architecture
  - pure

---
# FlashBlade — How It Works

<div class="kb-summary">
How FlashBlade works: a scale-out platform running Purity//FB that serves file (NFS, SMB) and S3 object from one namespace, with data VIPs on subnets, file systems and buckets, snapshots, replication and SafeMode; models are //S, //E and //EXA.

*Applies to: Everpure (formerly Pure Storage) FlashBlade, Purity//FB 4.x (documented through 4.8.6; management REST API 2.x)*
</div>

## Overview

<!-- b1-fb -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashBlade REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FB user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_c: "NFS, SMB,\nS3 clients"
n_fb: "FlashBlade,\nPurity//FB"
n_o: "File systems,\nbuckets"
n_p: "Pure1"
n_c -> n_fb: "data VIP"
n_fb -> n_o
n_fb -> n_p: "telemetry"
```

## Building Blocks

| Object | What it is |
|---|---|
| File system | NFS and SMB data (`purefs create`) |
| Object store account, user, access key | S3 tenancy and credentials |
| Bucket | S3 object container |
| Subnet, data VIP | Client-facing network addresses (`purenetwork vip create --servicelist data`) |
| Policies | Snapshot, NFS export, quota, lifecycle and access policies |
| Replica links | File system and bucket replication to another array |

## Platform

| Model | Positioning (Everpure) |
|---|---|
| FlashBlade//S | Scale-out unified fast file and object; scale capacity and performance independently |
| FlashBlade//E | All-flash repository storage where capacity and cost matter more than peak performance |
| FlashBlade//EXA | Highest throughput and metadata performance, for AI workloads |

Sources: [FlashBlade//S](https://support.everpuredata.com/r/flashblades/flashblades), [FlashBlade//E](https://support.everpuredata.com/r/flashbladee/flashbladee),
[FlashBlade//EXA](https://support.everpuredata.com/r/flashbladeexa/flashbladeexa).

## Verify

- You can name each object and where it is managed

---

## See also

- [FlashBlade — Design Standards](../design-standards/)
- [FlashBlade — Integrations](../integrations/)
- [FlashBlade — Deploy](../../deploy/)
