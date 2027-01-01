---
description: "FlashBlade ports: management and client protocols, from Everpure's public documentation."
tags:
  - flashblade
  - pure-storage
  - networking
  - firewall
  - ports

---
# FlashBlade — Ports

<div class="kb-summary">
Network ports for FlashBlade: management over HTTPS (GUI and REST API), and the standard client protocols NFS, SMB and S3 over the data VIPs. Get the full firewall list for your Purity//FB version from Everpure.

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
n_a: "Admins"
n_m: "Management"
n_c: "Clients"
n_d: "Data VIPs"
n_a -> n_m: "HTTPS"
n_c -> n_d: "NFS, SMB, S3"
```

## Ports

| Use | Where |
|---|---|
| GUI and REST API | HTTPS to the management address (`https://<array>/api/...`) |
| NFS, SMB, S3 | Data VIPs (`purenetwork vip create --servicelist data`) |

Earlier versions of this page listed port numbers we couldn't find in a public Everpure document;
they've been removed. Ask Everpure Technical Services for the complete list for your version.

## Verify

- Firewalls allow management and client traffic to the right addresses

---

## See also

- [Pure Storage FlashBlade — Architecture](../how-it-works/)
