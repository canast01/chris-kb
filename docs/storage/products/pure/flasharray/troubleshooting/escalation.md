---
description: "FlashArray escalation: support connectivity, case data and remote assist, from Everpure's public documentation."
tags:
  - pure
  - troubleshooting
search:
  boost: 1.5

---
# FlashArray — Escalation

<div class="kb-summary">
Escalating FlashArray issues to Everpure Technical Services: check phonehome and the support connection, gather alerts and diagnostics, open a case through Pure1 or Everpure support, and allow remote assist if Everpure asks.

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
n_d: "Diagnostics"
n_c: "Open case:\nPure1 or support"
n_ra: "Remote assist\nif asked"
n_d -> n_c
n_c -> n_ra
```

- Know the array name, Purity//FA version and when the issue started.
- Earlier versions of this page used commands that aren't in any public Everpure document; they've been
  removed.

## Steps

1. Confirm the support connection: `GET /api/2.59/support` (`phonehome_enabled`, `remote_assist_status`)
   and `GET /api/2.59/support/test`.
2. Collect [diagnostics](diagnostics.md) and save them with times.
3. Open a case with Everpure Technical Services (Pure1 or the support portal), with severity and business
   impact.
4. If Everpure asks, open a remote assist session (GUI, or REST `/support/remote-assist-sessions`).

```bash
purealert list
```

```text title="What to look for"
Note the alert codes and times; Everpure uses them to match logs from phonehome.
```

## Verify

- The case has the array, version, timeline and alerts

---

## See also

- [FlashArray — Diagnostics](../diagnostics/)
- [FlashArray — Common Issues](../common-issues/)
