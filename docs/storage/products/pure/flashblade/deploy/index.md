---
description: "FlashBlade deployment: install guides, data VIPs, file systems and first configuration, from Everpure's public documentation."
tags:
  - deployment
  - pure
search:
  boost: 1.5
---
# FlashBlade — Deploy

<div class="kb-summary">
FlashBlade deployment as far as public documents go: Everpure or a partner installs it following the site planning and install guides; you then create data VIPs, file systems and object accounts, connect identity services and Pure1.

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
n_i: "Install by Everpure\nor partner"
n_v: "Data VIP"
n_f: "File systems,\nbuckets"
n_d: "Identity, Pure1"
n_i -> n_v
n_v -> n_f
n_f -> n_d
```

- Hardware installation follows Everpure's [FlashBlade//S install and upgrade guides](https://support.everpuredata.com/r/flashblades/flashblades-install-and-upgrade-guides)
  or [FlashBlade//E quick installation guide](https://support.everpuredata.com/r/flashbladee/flashbladee-quick-installation-guide).
- Earlier versions of this page used a `purefb` CLI that doesn't exist; it's been replaced.

## First Configuration

```bash
purenetwork vip create --address 10.20.30.40 --servicelist data data-vip1
purefs create backups01 --size 32T --default-exports nfs
purefs add backups01 --protocol nfsv4.1
purefs list
purenetwork list --filter 'services="data"'
```

```text title="What to look for"
purenetwork list shows the data VIP with its address; purefs list shows the file system, its size and
enabled protocols. Clients mount the file system through the data VIP.
```

## Verify

- A client mounts the file system through the data VIP

---

## See also

- [Flashblade — Procedures](../operations/procedures/)
- [Flashblade — Common Issues](../troubleshooting/common-issues/)
- [Flashblade — How It Works](../architecture/how-it-works/)
