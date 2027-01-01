---
description: "FlashArray deployment: what Everpure installs, and the first configuration tasks with verified commands, from Everpure's public documentation."
tags:
  - deployment
  - pure
search:
  boost: 1.5
---
# FlashArray — Deploy

<div class="kb-summary">
FlashArray deployment, as far as public documents go: Everpure or a partner installs the array; you then configure DNS, NTP, directory services, hosts, volumes, protection groups and Pure1 connectivity with the GUI, CLI or REST API.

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
n_i: "Install by Everpure\nor partner"
n_n: "DNS, NTP,\ndirectory"
n_h: "Hosts, volumes"
n_p: "Protection groups"
n_i -> n_n
n_n -> n_h
n_h -> n_p
```

- Physical installation and first-time setup are done by Everpure or a certified partner.
- Have the network design ready: management, iSCSI or FC, replication and (for File Services) file VIFs.

## First Configuration

```bash
purearray setattr --ntpserver ntp1.example.local,ntp2.example.local
puredns setattr --nameservers 10.0.0.10,10.0.0.11
purehost create --iqnlist iqn.1998-01.com.vmware:esx01 esx01
purevol create --size 2T vol01
purehost connect --vol vol01 esx01
```

```text title="What to look for"
Each command lists the object it created or changed. Check with purearray list, puredns list,
purehost list and purevol list. An error message means nothing was changed.
```

Next: [directory services](../security/authentication.md), [protection groups](../operations/backup-restore.md)
and Pure1 connectivity.

## Verify

- `purehost list` shows the host with its initiators, and the host sees the volume

---

## See also

- [Flasharray — Procedures](../operations/procedures/)
- [Flasharray — Common Issues](../troubleshooting/common-issues/)
- [Flasharray — How It Works](../architecture/how-it-works/)
