---
description: "FlashArray Purity//FA upgrades: Pure1 self-service and the puresw CLI workflow, from Everpure's public documentation."
tags:
  - operations
  - pure

---
# FlashArray — Install and Upgrade

<div class="kb-summary">
Upgrading Purity//FA from Everpure's public guides: Pure1 self-service is the recommended method; on the array, puresw lists available versions, runs upgrade checks, downloads the bundle and runs the upgrade interactively or semi-interactively, controller by controller.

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
n_l: "puresw list --catalog"
n_c: "puresw check"
n_d: "puresw download"
n_u: "puresw upgrade"
n_v: "Verify"
n_l -> n_c
n_c -> n_d
n_d -> n_u
n_u -> n_v
```

- Everpure recommends upgrading from Pure1 (self-service). Some upgrades are assisted by Everpure.
- The array needs working phonehome to download bundles from the Everpure cloud.
- Earlier versions of this page had a lifecycle table with estimated dates; it's been removed.

## Upgrade With puresw

```bash
puresw list --catalog
puresw check start Purity//FA --version 6.12.4
puresw check list
puresw download --version 6.12.4 Purity//FA
puresw list
puresw upgrade start --mode interactive --version 6.12.4 Purity//FA
puresw upgrade list
```

```text title="What to look for"
--catalog shows the versions and upgrade path for your array. Checks must finish without failures
(puresw check show-detail explains a failure). The download can take a while. During an interactive
upgrade, puresw upgrade list shows a step ID; use puresw upgrade show-step-detail, then
puresw upgrade continue, retry or abort with that step ID before each controller reboots.
```

Everpure marks its CLI upgrade article as restricted content, so this page only summarizes it. Read
[Purity//FA Self-Service Upgrade via Array CLI](https://support.everpuredata.com/r/purityfa-upgrades/purity-self-service-upgrade-via-array-cli)
before you start.

## Verify

- `puresw upgrade list` shows the upgrade finished, and health checks pass

---

## See also

- [FlashArray — Procedures](../procedures/)
- [FlashArray — Health Checks](../health-checks/)
- [FlashArray — Deploy](../../deploy/)
