---
description: "FlashArray design standards: SAN, iSCSI, host and replication design, from Everpure's public documentation."
tags:
  - architecture
  - pure

---
# FlashArray — Design Standards

<div class="kb-summary">
FlashArray design guidance from Everpure's SAN guidelines: single-initiator multi-target FC zoning, use every array port, avoid ISLs and routed iSCSI, MTU 1500 unless jumbo frames are configured end to end, at least 8 iSCSI sessions per host, and ActiveCluster within 11 ms RTT.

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
n_z: "FC zoning"
n_p: "All ports used"
n_i: "iSCSI not routed"
n_r: "Replication\nRTT <= 11 ms"
n_z -> n_p
n_p -> n_i
n_i -> n_r
```

## SAN

| Area | Guidance |
|---|---|
| FC zoning | Single initiator to multiple targets; use all FlashArray FC ports |
| Fabric | Avoid ISLs (watch for frame discards if you can't); keep port speeds consistent; fix CRC errors |
| CPU per port | On non-XL models each FC port's I/O runs on one CPU core, so spread host I/O across ports |
| iSCSI | Don't route it; MTU 1500 unless jumbo frames are needed (then end to end); use all interfaces; at least 8 sessions per host; VLAN tagging is supported |
| Blade chassis | Count oversubscription through embedded switches; use all external ports |

## Replication

- ActiveCluster sync replication needs 11 ms round-trip time or less, over Ethernet (TCP 8117) or FC.
- A mediator must sit in a third failure domain; the Pure1 Cloud Mediator is the default.

Source: [SAN Guidelines for Maximizing Everpure Performance](https://support.everpuredata.com/r/flasharray-block-services/san-guidelines-for-maximizing-everpure-performance).

## Verify

- Zoning, port use and MTU match these rules on every host

---

## See also

- [FlashArray — How It Works](../how-it-works/)
- [FlashArray — Integrations](../integrations/)
- [FlashArray — Deploy](../../deploy/)
