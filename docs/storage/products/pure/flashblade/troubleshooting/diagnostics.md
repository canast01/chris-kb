---
description: "FlashBlade diagnostics using REST API 2.x paths from the official specification."
tags:
  - pure
  - troubleshooting
search:
  boost: 1.5

---
# FlashBlade — Diagnostics

<div class="kb-summary">
FlashBlade diagnostics to gather before escalation: open alerts, hardware and blade status, network interface state, recent audits, and the support connection test, all from the REST API.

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
n_a: "Alerts, audits"
n_h: "Hardware"
n_n: "Network"
n_s: "Support test"
n_a -> n_h
n_h -> n_n
n_n -> n_s
```

- Phone home sends logs to Everpure; check the support connection first.

## Collect

```bash
curl -s --cacert fb-ca.pem -H "x-auth-token: $FB_SESSION" "https://fb01.example.local/api/2.31/alerts?filter=state='open'" > alerts.json
curl -s --cacert fb-ca.pem -H "x-auth-token: $FB_SESSION" https://fb01.example.local/api/2.31/hardware > hardware.json
curl -s --cacert fb-ca.pem -H "x-auth-token: $FB_SESSION" https://fb01.example.local/api/2.31/support/test > support-test.json
```

```text title="What to look for"
Three JSON files with the time you collected them. Attach them to the Everpure case.
```

## Verify

- The files are saved and attached to the case

---

## See also

- [FlashBlade — Common Issues](../common-issues/)
- [FlashBlade — Escalation](../escalation/)
- [FlashBlade — Health Checks](../../operations/health-checks/)
