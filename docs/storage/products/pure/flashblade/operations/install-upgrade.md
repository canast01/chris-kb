---
description: "FlashBlade install and upgrade, from Everpure's public documentation."
tags:
  - operations
  - pure

---
# FlashBlade — Install and Upgrade

<div class="kb-summary">
FlashBlade installation and upgrades: Everpure or a partner installs following the FlashBlade//S and //E install guides; Purity//FB upgrades are planned with Everpure (self-service through Pure1 where offered) and checked against release notes.

*Applies to: Everpure (formerly Pure Storage) FlashBlade, Purity//FB 4.x (documented through 4.8.6; management REST API 2.x)*
</div>

## Before you begin

<!-- b1-fb -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashBlade REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FB user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```mermaid
flowchart LR
    P["Plan, release notes"] --> U["Upgrade via Pure1<br/>or Everpure"] --> V["Verify health"]
```

- Read the release notes for the target Purity//FB version first.
- Earlier versions of this page had a version table we couldn't verify; it's been removed.

## Steps

1. Check health ([Health Checks](health-checks.md)) and open alerts.
2. Plan the upgrade with Everpure, or use Pure1 self-service where it's offered for your array.
3. After the upgrade, confirm the version (`GET /api/2.31/arrays`, field `version`) and health.

Install guides: [FlashBlade//S](https://support.everpuredata.com/r/flashblades/flashblades-install-and-upgrade-guides),
[FlashBlade//E](https://support.everpuredata.com/r/flashbladee/installing-flashbladee).

```bash
curl -s --cacert fb-ca.pem -H "x-auth-token: $FB_SESSION" https://fb01.example.local/api/2.31/arrays | jq '.items[] | {name, version}'
```

```text title="What to look for"
The array name and its Purity//FB version.
```

## Verify

- The version is the target, and health checks pass

---

## See also

- [FlashBlade — Procedures](../procedures/)
- [FlashBlade — Health Checks](../health-checks/)
- [FlashBlade — Deploy](../../deploy/)
