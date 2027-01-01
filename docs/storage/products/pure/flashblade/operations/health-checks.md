---
description: "FlashBlade health check routine using REST API 2.x paths from the official specification."
tags:
  - operations
  - pure

---
# FlashBlade — Health Checks

<div class="kb-summary">
A runnable FlashBlade health routine over the REST API 2.x: open alerts, hardware and drives, blades, array space, and the support connection, with what to look for.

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
n_a: "Alerts"
n_h: "Hardware,\nblades, drives"
n_s: "Space"
n_p: "Support link"
n_a -> n_h
n_h -> n_s
n_s -> n_p
```

- Use a read-only admin's API token. The token is read from a prompt, not typed into the command.

## Run This Routine

```bash
read -rs PURE_API_TOKEN
FB_SESSION=$(curl -s -D - -o /dev/null --cacert fb-ca.pem -X POST -H "api-token: $PURE_API_TOKEN" https://fb01.example.local/api/login | awk 'tolower($1)=="x-auth-token:" {print $2}' | tr -d '\r')
curl -s --cacert fb-ca.pem -H "x-auth-token: $FB_SESSION" "https://fb01.example.local/api/2.31/alerts?filter=state='open'" | jq '.items[] | {severity, summary}'
curl -s --cacert fb-ca.pem -H "x-auth-token: $FB_SESSION" "https://fb01.example.local/api/2.31/hardware" | jq '.items[] | select(.status != "healthy" and .status != "unused") | {name, status}'
curl -s --cacert fb-ca.pem -H "x-auth-token: $FB_SESSION" "https://fb01.example.local/api/2.31/blades" | jq '.items[] | {name, status}'
curl -s --cacert fb-ca.pem -H "x-auth-token: $FB_SESSION" "https://fb01.example.local/api/2.31/arrays/space" | jq '.items[] | {capacity, space}'
curl -s --cacert fb-ca.pem -H "x-auth-token: $FB_SESSION" "https://fb01.example.local/api/2.31/support/test" | jq '.items'
```

```text title="What to look for"
No open critical or warning alerts you haven't triaged. The hardware query prints nothing when every
component is healthy or an unused slot; check the blades list too. Space within your threshold. The support test passes.
An error or empty output from the login or alerts call means UNKNOWN, not healthy.
```

Then check Pure1 for capacity trends and alerts.

## Verify

- No unexplained alerts, and capacity is within plan

---

## See also

- [FlashBlade — Procedures](../procedures/)
- [FlashBlade — CLI Reference](../cli-reference/)
- [FlashBlade — Common Issues](../../troubleshooting/common-issues/)
