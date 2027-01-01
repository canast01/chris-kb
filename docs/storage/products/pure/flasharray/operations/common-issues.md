---
description: "FlashArray common operational issues with first checks, from Everpure's public documentation."
tags:
  - operations
  - pure

---
# FlashArray — Common Issues

<div class="kb-summary">
Common FlashArray operational issues and first checks from Everpure's public guidance: path and performance problems from SAN design, failed upgrade checks, directory login failures, replication beyond 11 ms, and SafeMode object counts.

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
n_s: "Symptom"
n_c: "First check"
n_f: "Fix or\nEverpure support"
n_s -> n_c
n_c -> n_f
```

- Collect the facts first: alerts, recent changes and the affected hosts.

## Issues

| Symptom | First check |
|---|---|
| High latency on some hosts | Unbalanced ports, ISLs or oversubscribed blade uplinks ([Design Standards](../architecture/design-standards.md)) |
| iSCSI drops | Routed iSCSI, MTU mismatch, too few sessions |
| Upgrade check failed | `puresw check show-detail`, then fix or call Everpure |
| Directory login fails | `pureds test`, LDAPS certificate, role group names |
| Replication slow or async only | Round-trip time above 11 ms |
| Object count growing | SafeMode retention on busy vVols or CBT backups |

```bash
pureds test
```

```text title="What to look for"
The test says whether the array can reach and bind to the directory.
```

## Verify

- The symptom is gone after the fix

---

## See also

- [FlashArray — Backup & Restore](backup-restore.md)
- [FlashArray — CLI Reference](cli-reference.md)
- [FlashArray — Health Checks](health-checks.md)
- [FlashArray — Operations](index.md)
- [FlashArray — Architecture](../../architecture/)
- [FlashArray — Initial Deployment](../../deploy/)
- [FlashArray — Security](../../security/)
- [FlashArray — Troubleshooting](../../troubleshooting/)
