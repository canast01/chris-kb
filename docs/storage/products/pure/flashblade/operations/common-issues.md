---
description: "FlashBlade operational issues with first checks."
tags:
  - operations
  - pure

---
# FlashBlade — Operational Issues

<div class="kb-summary">
Common FlashBlade operational issues and first checks: clients can't mount (data VIP, exports, identity), slow throughput (network, LAG, client count), replication lag, and capacity growth.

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
n_s: "Symptom"
n_c: "First check"
n_f: "Fix or Everpure"
n_s -> n_c
n_c -> n_f
```

## Issues

| Symptom | First check |
|---|---|
| Clients can't mount | Data VIP reachable, export rules, protocol enabled on the file system |
| SMB access denied | Active Directory membership and ACL style |
| Slow throughput | Network path, link aggregation, number of client connections |
| Replication behind | Replica link status and recovery point |
| Space growing | Snapshots and retention, array space |

```bash
purenetwork list --filter 'services="data"'
```

```text title="What to look for"
The data VIPs clients should use, with their addresses.
```

## Verify

- The symptom is gone after the fix

---

## See also

- [FlashBlade — Backup & Restore](backup-restore.md)
- [FlashBlade — CLI Reference](cli-reference.md)
- [FlashBlade — Health Checks](health-checks.md)
- [FlashBlade — Operations](index.md)
- [FlashBlade — Architecture](../../architecture/)
- [FlashBlade — Initial Deployment](../../deploy/)
- [FlashBlade — Security](../../security/)
- [FlashBlade — Troubleshooting](../../troubleshooting/)
