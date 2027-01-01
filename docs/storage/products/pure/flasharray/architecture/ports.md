---
description: "FlashArray ports: iSCSI, replication and management, from Everpure's public documentation."
tags:
  - pure-storage
  - flasharray
  - networking
  - firewall
  - ports
  - storage

---
# FlashArray — Ports

<div class="kb-summary">
Network ports for FlashArray that Everpure's public documents state: iSCSI on TCP 3260, ActiveCluster sync replication on TCP 8117 (or FC), and HTTPS for the GUI and REST API; check Everpure's firewall documentation for the full list.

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
n_h: "Hosts"
n_fa: "FlashArray"
n_fb: "Peer array"
n_a: "Admins"
n_h -> n_fa: "iSCSI 3260"
n_fa -> n_fb: "sync replication 8117"
n_a -> n_fa: "HTTPS"
```

## Documented Ports

| Use | Port | Source |
|---|---|---|
| iSCSI | TCP 3260 | Everpure RHEL and Oracle iSCSI best practices |
| ActiveCluster sync replication | TCP 8117 over Ethernet, or Fibre Channel | ActiveCluster guide |
| GUI and REST API | HTTPS | REST API guide (`https://<array>/api/...`) |

Earlier versions of this page listed more ports we couldn't find in a public Everpure document; they've
been removed. Get the complete list for your Purity//FA version from Everpure Technical Services.

## Verify

- Firewalls allow these ports between the right endpoints

---

## See also

- [Pure FlashArray — Architecture](../how-it-works/)
- [Pure FlashArray — Deploy](../../deploy/)
- [Pure FlashArray — Operations](../../operations/)
- [Pure FlashArray — Troubleshooting](../../troubleshooting/)
