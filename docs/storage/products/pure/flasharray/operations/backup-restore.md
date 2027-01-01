---
description: "FlashArray backup and restore: protection groups, snapshots, SafeMode, CloudSnap and replication, from Everpure's public documentation."
tags:
  - operations
  - pure

---
# FlashArray — Backup and Restore

<div class="kb-summary">
FlashArray data protection: protection groups schedule snapshots and replication, SafeMode makes snapshots immutable for an eradication timer period, CloudSnap offloads snapshots to object targets, and ActiveDR or ActiveCluster replicate pods.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x (documented through 6.12.4, REST API 2.59)*
</div>

## Before you begin

<!-- b1-fa -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashArray REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FA user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_v: "Volumes"
n_pg: "Protection group"
n_s: "Snapshots\n(SafeMode)"
n_r: "Replica array"
n_o: "CloudSnap target"
n_v -> n_pg
n_pg -> n_s
n_s -> n_r
n_s -> n_o
```

- Earlier versions of this page used a snapshot command that doesn't exist; snapshots are managed with
  `purevol` and `purepgroup`.

## Protection Groups

```bash
purepgroup create pg-app01
purevol add --pgroup pg-app01 vol01
purepgroup snap --replicate-now pg-app01
purevol list --snap vol01
```

```text title="What to look for"
The protection group lists its volumes, and purevol list --snap shows the new snapshot with its time.
Set schedules and retention for snapshots and replication on the protection group (GUI or REST).
```

## SafeMode

SafeMode snapshots are immutable and can't be eradicated until the eradication timer passes. Plan for
higher object counts and monitor them; with vVols, run Purity//FA 6.1.8 or later first.

## Off-Array Copies

| Option | Use |
|---|---|
| Async replication | Protection group to another FlashArray |
| ActiveDR | Continuous async replication of a pod ([promote and demote](procedures.md)) |
| ActiveCluster | Synchronous, RPO 0 |
| CloudSnap | Snapshots to AWS S3, Azure Blob, FlashBlade S3 or Wasabi; restore to any connected FlashArray |

Source: [CloudSnap](https://support.everpuredata.com/r/cloudsnap/cloudsnap).

## Verify

- A test restore from a snapshot works, and replication is current

---

## See also

- [FlashArray — Procedures](../procedures/)
- [FlashArray — Health Checks](../health-checks/)
- [FlashArray — Common Issues](../../troubleshooting/common-issues/)
