---
description: "FlashBlade CLI quick reference: commands confirmed in Everpure's public documentation."
tags:
  - operations
  - pure

---
# FlashBlade — CLI Reference

<div class="kb-summary">
Purity//FB CLI commands that appear in Everpure's public documents. The full CLI reference needs a support login, so this page is short; use the REST API for everything else.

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
n_n: "purenetwork"
n_f: "purefs"
n_n -> n_f
```

- Earlier versions of this page listed hundreds of lines of a `purefb` CLI that doesn't exist. On a
  FlashBlade the commands are named by object (for example `purefs`, `purenetwork`).

## Confirmed Commands

| Task | Command |
|---|---|
| Create a data VIP | `purenetwork vip create --address <ip> --servicelist data <name>` |
| List data interfaces | `purenetwork list --filter 'services="data"'` |
| Create a file system | `purefs create <name> --size <size> --default-exports nfs` |
| Add a protocol | `purefs add <name> --protocol nfsv4.1` |
| List file systems | `purefs list` |

```bash
purefs list
```

```text title="What to look for"
Each file system with its size and protocols.
```

---

## See also

- [FlashBlade — Procedures](../procedures/)
- [FlashBlade — Scripts](../scripts/)
- [FlashBlade — Health Checks](../health-checks/)
