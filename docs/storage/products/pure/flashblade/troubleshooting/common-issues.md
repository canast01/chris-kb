---
description: "FlashBlade troubleshooting with REST checks, from Everpure's public documentation."
tags:
  - pure
  - troubleshooting
search:
  boost: 1.5

---
# FlashBlade — Troubleshooting Common Issues

<div class="kb-summary">
Troubleshooting FlashBlade: open alerts first, then data VIPs and network, file system protocols and exports, identity services, replication links, and hardware status through the REST API.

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
n_a: "Open alerts"
n_n: "Network, VIPs"
n_f: "File systems"
n_i: "Identity"
n_r: "Replication"
n_a -> n_n
n_n -> n_f
n_f -> n_i
n_i -> n_r
```

- Earlier versions of this page used a `purefb` CLI that doesn't exist.

## Checks

| Area | Check |
|---|---|
| Alerts | `GET /api/2.31/alerts?filter=state='open'` |
| Network | `GET /api/2.31/network-interfaces`, `POST /api/2.31/network-interfaces/ping` |
| File systems | `purefs list`, `GET /api/2.31/file-systems` |
| Identity | `GET /api/2.31/directory-services/test`, `/active-directory/test` |
| Replication | `GET /api/2.31/file-system-replica-links` |
| Hardware | `GET /api/2.31/hardware`, `/blades`, `/drives` |

```bash
purefs list
```

```text title="What to look for"
The affected file system exists with the protocol clients use.
```

## Verify

- The issue is resolved and no alerts remain

---

## See also

- [FlashBlade — Diagnostics](../diagnostics/)
- [FlashBlade — Escalation](../escalation/)
- [FlashBlade — Health Checks](../../operations/health-checks/)
