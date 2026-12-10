---
description: "FlashArray health check routine: CLI and REST checks with what to look for, from Everpure's public documentation."
tags:
  - operations
  - pure

---
# FlashArray — Health Checks

<div class="kb-summary">
A runnable FlashArray health routine using commands and REST paths from Everpure's public documents: open alerts, controllers and hardware, drives, capacity and data reduction, ports, replication, and Pure1.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x (documented through 6.12.4, REST API 2.59)*
</div>

## Before you begin

<!-- b1-fa -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashArray REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FA user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```mermaid
flowchart LR
    A["Alerts"] --> H["Controllers,<br/>hardware, drives"] --> C["Capacity"] --> R["Replication"] --> P["Pure1"]
```

- Read-only checks; a readonly role is enough.

## Run This Routine

```bash
purealert list
purearray list --controller
purehw list
puredrive list
purearray list --space
pureport list
purepod list
```

```text title="What to look for"
purealert list: no open critical or warning alerts you haven't triaged.
purearray list --controller: both controllers ready, one primary and one secondary.
purehw list and puredrive list: every component ok, no failed or missing drives.
purearray list --space: capacity used and data reduction in line with last week.
pureport list: all expected host-facing ports present. purepod list: pods online on both arrays.
Any error, or a command that returns nothing, means UNKNOWN, not healthy.
```

## The Same by REST

`GET /api/2.59/alerts?filter=state='open'`, `/arrays/space` (`capacity`, `space.total_physical`,
`space.data_reduction`), `/hardware`, `/drives`, `/pods`. See [Scripts](scripts.md).

Then check Pure1 for the array's alerts and capacity forecast.

## Verify

- No unexplained alerts, and capacity trend is acceptable

---

## See also

- [FlashArray — Procedures](../procedures/)
- [FlashArray — CLI Reference](../cli-reference/)
- [FlashArray — Common Issues](../../troubleshooting/common-issues/)
