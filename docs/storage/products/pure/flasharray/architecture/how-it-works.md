---
description: "FlashArray architecture: controllers, volumes and hosts, data reduction, encryption, snapshots, pods and Pure1, from Everpure's public documentation."
tags:
  - architecture
  - pure

---
# FlashArray — How It Works

<div class="kb-summary">
How a FlashArray serves data: two controllers running Purity//FA present volumes to hosts over FC, iSCSI or NVMe; data is reduced and encrypted at rest; protection groups take snapshots and replicate; pods add ActiveCluster and ActiveDR replication; Pure1 receives telemetry.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x (documented through 6.12.4, REST API 2.59)*
</div>

## Overview

<!-- b1-fa -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashArray REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FA user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_h: "Hosts: FC, iSCSI,\nNVMe"
n_c: "Two controllers,\nPurity//FA"
n_v: "Volumes,\nprotection groups, pods"
n_p: "Pure1"
n_h -> n_c
n_c -> n_v
n_c -> n_p: "telemetry"
```

## Building Blocks

| Object | What it is |
|---|---|
| Volume | A block device presented to hosts (`purevol create --size`) |
| Host, host group | Initiators (WWNs, IQNs, NQNs) grouped for connections (`purehost create`) |
| Protection group | Volumes or hosts with a snapshot and replication schedule (`purepgroup`) |
| Pod | A consistency group and namespace for ActiveCluster and ActiveDR (`purepod`) |
| File system, managed directory | FlashArray File Services objects (Purity//FA 6.3.0 or later) |

## Data Path

1. Hosts reach the array over Fibre Channel, iSCSI or NVMe-oF; both controllers serve I/O.
2. Data at rest is encrypted with AES-256; the module holds FIPS 140-2 and 140-3 certificates.
3. Snapshots and protection groups give fast recovery points; SafeMode makes snapshots immutable
   for an eradication timer period.
4. ActiveCluster replicates synchronously (RPO 0) between two arrays; ActiveDR replicates
   continuously and asynchronously.
5. Arrays send telemetry to Pure1 (phonehome), which also hosts the cloud mediator for ActiveCluster.

See [Everpure FlashArray Block Services](https://support.everpuredata.com/r/flasharray-block-services/flasharray-block-services).

## Verify

- You can name each object and the command or screen that manages it

---

## See also

- [FlashArray — Design Standards](../design-standards/)
- [FlashArray — Integrations](../integrations/)
- [FlashArray — Deploy](../../deploy/)
