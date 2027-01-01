---
description: "FlashBlade escalation from Everpure's public documentation."
tags:
  - pure
  - troubleshooting
search:
  boost: 1.5

---
# FlashBlade — Escalation

<div class="kb-summary">
Escalating FlashBlade issues to Everpure Technical Services: check the support connection, collect diagnostics, open a case through Pure1 or the support portal, and allow remote assist if asked.

*Applies to: Everpure (formerly Pure Storage) FlashBlade, Purity//FB 4.x (documented through 4.8.6; management REST API 2.x)*
</div>

## Before you begin

<!-- b1-fb -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashBlade REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FB user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_d: "Diagnostics"
n_c: "Open case"
n_r: "Remote assist\nif asked"
n_d -> n_c
n_c -> n_r
```

## Steps

1. `GET /api/2.31/support` and `/support/test`: phone home works.
2. Collect [diagnostics](diagnostics.md).
3. Open a case with Everpure Technical Services with impact and timeline.
4. Allow remote assist if Everpure asks.

```bash
curl -s --cacert fb-ca.pem -H "x-auth-token: $FB_SESSION" https://fb01.example.local/api/2.31/support | jq '.items'
```

```text title="What to look for"
Phone home enabled, and the remote assist state.
```

## Verify

- The case has the array, version, timeline and alerts

---

## See also

- [FlashBlade — Diagnostics](../diagnostics/)
- [FlashBlade — Common Issues](../common-issues/)
