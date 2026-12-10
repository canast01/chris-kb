---
description: "FlashArray diagnostics: CLI and REST data to collect, and SAN switch data, from Everpure's public documentation."
tags:
  - pure
  - troubleshooting
search:
  boost: 1.5

---
# FlashArray — Diagnostics

<div class="kb-summary">
Gathering FlashArray diagnostics: alerts, audit trail, hardware and drives, port and initiator state, array connections and pods, plus switch-side data that Everpure asks for; phonehome sends logs to Everpure.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x (documented through 6.12.4, REST API 2.59)*
</div>

## Before you begin

<!-- b1-fa -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashArray REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FA user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```mermaid
flowchart LR
    A["Alerts, audit"] --> H["Hardware, drives"] --> N["Ports, initiators"] --> R["Connections, pods"] --> S["Switch data"]
```

- Phonehome sends logs and telemetry to Everpure; check it works before opening a case.
- Earlier versions of this page used a diagnostics command that isn't in any public Everpure document;
  it's been removed.

## Collect

```bash
purealert list
pureaudit list
purehw list --all
puredrive list
pureport list --initiator
purearray list --connect
purepod list
```

```text title="What to look for"
Save the output with the time. Connected arrays should show as connected, and every expected initiator
should be logged in. Note any component that isn't ok.
```

For SAN issues, Everpure asks for switch data: see
[How To Collect SAN Switch Information for Troubleshooting](https://support.everpuredata.com/r/flasharray-block-services/problem-150).
REST: `GET /api/2.59/support/test` checks the connection to Everpure Support.

## Verify

- The output is saved and attached to the case

---

## See also

- [FlashArray — Common Issues](../common-issues/)
- [FlashArray — Escalation](../escalation/)
