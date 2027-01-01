---
description: "FlashBlade learning path mapped to the FBSP exam domains."
tags:
  - learning-path
  - pure

---
# FlashBlade — Learning Path

<div class="kb-summary">
A study path to the Everpure Certified FlashBlade Storage Professional (FBSP) exam, written to Purity//FB 4.5.x: array admin 20%, protocol admin 30%, monitoring 10%, cyber resilience 20%, troubleshooting 20%.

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
n_a: "Array admin 20%"
n_p: "Protocols 30%"
n_m: "Monitoring 10%"
n_c: "Resilience 20%"
n_t: "Troubleshooting 20%"
n_a -> n_p
n_p -> n_m
n_m -> n_c
n_c -> n_t
```

## FBSP Exam

60 scored questions plus about 20 unscored, 120 minutes, US$300, online proctored, valid 3 years,
written to Purity//FB 4.5.x.

| Domain | Weight | Study here |
|---|---|---|
| Array administration: networking, identity, API tokens, architecture | 20% | [How It Works](../architecture/how-it-works.md), [Authentication](../security/authentication.md) |
| Protocol administration: NFS, SMB, S3 | 30% | [Procedures](../operations/procedures.md) |
| Monitoring: Pure1, performance, capacity | 10% | [Health Checks](../operations/health-checks.md) |
| Cyber resilience: snapshots, SafeMode, replication, encryption | 20% | [Backup and Restore](../operations/backup-restore.md) |
| Troubleshooting: performance, ACLs, identity, alerts | 20% | [Troubleshooting](../troubleshooting/common-issues.md) |

The implementation exam (FBIS) also targets 4.5.x and focuses on installs, upgrades and expansions.

---

## See also

- [Flashblade — Deploy](../../deploy/)
