---
description: "FlashArray learning path mapped to the FASP exam domains, with links to the pages that cover each one."
tags:
  - learning-path
  - pure

---
# FlashArray — Learning Path

<div class="kb-summary">
A study path to the Everpure Certified FlashArray Storage Professional (FASP) exam: 60 scored questions in 120 minutes, written to Purity//FA 6.7, across administration 30%, monitoring 20%, troubleshooting 20%, data resilience 17% and FlashArray File 13%.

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
n_a: "Admin 30%"
n_m: "Monitoring 20%"
n_t: "Troubleshooting 20%"
n_r: "Resilience 17%"
n_f: "File 13%"
n_a -> n_m
n_m -> n_t
n_t -> n_r
n_r -> n_f
```

## FASP Exam

60 scored multiple-choice questions plus about 20 unscored, 120 minutes, US$300, online proctored, valid
3 years, written to Purity//FA 6.7. Everpure suggests hands-on FlashArray experience first.

| Domain | Weight | Study here |
|---|---|---|
| Administration: volumes, hosts, upgrades, security | 30% | [Procedures](../operations/procedures.md), [Install and Upgrade](../operations/install-upgrade.md), [Authentication](../security/authentication.md) |
| Monitoring: Pure1, capacity, data reduction | 20% | [Health Checks](../operations/health-checks.md) |
| Troubleshooting: ports, alerts, replication config | 20% | [Common Issues](../troubleshooting/common-issues.md) |
| Data resilience: snapshots, SafeMode, replication | 17% | [Backup and Restore](../operations/backup-restore.md) |
| FlashArray File: DNS, AD join, protocols | 13% | [Procedures](../operations/procedures.md) |

The implementation exam (FAIS) is written to Purity//FA 6.11.x and covers pre-install, install, upgrade
and post-install.

---

## See also

- [Flasharray — Deploy](../../deploy/)
