---
description: "FlashArray troubleshooting: SAN paths, host connectivity, ActiveCluster and directory issues, from Everpure's public documentation."
tags:
  - pure
  - troubleshooting
search:
  boost: 1.5

---
# FlashArray — Troubleshooting Common Issues

<div class="kb-summary">
Troubleshooting FlashArray problems Everpure documents publicly: host path and performance issues traced to SAN design, iSCSI and NVMe-TCP host problems on Linux, ActiveCluster mediator and replication-link failures, and directory login failures.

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
n_a: "purealert list"
n_p: "Paths, ports"
n_r: "Replication,\nmediator"
n_e: "Everpure support"
n_s -> n_a
n_a -> n_p
n_p -> n_r
n_r -> n_e
```

- Check `purealert list` first; many alerts link to an Everpure KB article (`knowledge_base_url` in REST).
- Earlier versions of this page used a snapshot command that doesn't exist; it's been removed.

## Issues

| Symptom | First checks |
|---|---|
| Latency on some hosts only | Ports unbalanced, ISLs, blade oversubscription, CRC errors ([SAN guidelines](https://support.everpuredata.com/r/flasharray-block-services/san-guidelines-for-maximizing-everpure-performance)) |
| iSCSI paths flapping or slow on Linux | Routing, MTU, firewall (TCP 3260), session count; Everpure has RHEL iSCSI and NVMe-TCP troubleshooting articles |
| Host sees no volume | `purehost list` initiators, `purehost connect --vol`, zoning |
| ActiveCluster pod not in sync | Replication links, RTT above 11 ms, mediator reachable from both sites |
| Both arrays lost the mediator | Pre-election keeps the pre-elected array online if the link then fails; restore mediator access |
| Directory users can't log in | `pureds test`, LDAPS certificate, role groups |

```bash
purealert list
pureport list --initiator
purepod list
```

```text title="What to look for"
Open alerts with their component; host initiators logged in on the expected ports; pods online on both
arrays. Missing initiators point to zoning or host configuration.
```

## Verify

- The symptom is gone and no new alerts appear

---

## See also

- [FlashArray — Diagnostics](../diagnostics/)
- [FlashArray — Escalation](../escalation/)
- [FlashArray — Health Checks](../../operations/health-checks/)
