---
description: "FlashBlade backup and restore: snapshots, SafeMode, WORM and replication, from Everpure's public documentation and REST spec."
tags:
  - operations
  - pure

---
# FlashBlade — Backup and Restore

<div class="kb-summary">
FlashBlade data protection from Everpure's documents: file system snapshots with snapshot policies, SafeMode and WORM, file system replication with replica links, and bucket replication and versioning for S3.

*Applies to: Everpure (formerly Pure Storage) FlashBlade, Purity//FB 4.x (documented through 4.8.6; management REST API 2.x)*
</div>

## Before you begin

<!-- b1-fb -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashBlade REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FB user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_f: "File systems"
n_s: "Snapshots,\nSafeMode"
n_r: "Replica links"
n_b: "Buckets"
n_br: "Bucket replication,\nversioning"
n_f -> n_s
n_s -> n_r
n_b -> n_br
```

- Earlier versions of this page used a `purefb` CLI that doesn't exist.

## Protection

| Feature | REST resource |
|---|---|
| File system snapshots | `/file-system-snapshots`, snapshot policies `/policies` |
| Replication | `/file-system-replica-links`, `/bucket-replica-links` |
| WORM | `/file-systems/worm-data-policies` |
| SafeMode | Everpure lists SafeMode among FlashBlade file protection features |

```bash
curl -s --cacert fb-ca.pem -H "x-auth-token: $FB_SESSION" https://fb01.example.local/api/2.31/file-system-replica-links | jq '.items[] | {local_file_system: .local_file_system.name, status, recovery_point}'
```

```text title="What to look for"
Each replica link with its status and recovery point (the time of the last replicated snapshot, in
milliseconds since 1970). A recovery point that stops moving means replication is falling behind.
```

## Verify

- A test restore works, and replica links are current

---

## See also

- [FlashBlade — Procedures](../procedures/)
- [FlashBlade — Health Checks](../health-checks/)
- [FlashBlade — Common Issues](../../troubleshooting/common-issues/)
