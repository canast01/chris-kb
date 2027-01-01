---
description: "Pure1 alerts: severity, state, notifications and API access."
tags:
  - pure

---
# Pure1 — Alerts

<div class="kb-summary">
Pure1 alerts: Pure1 collects array alerts with a severity (info, warning, critical, hidden) and a state (open, closing, closed); set notifications in Pure1 Manage and read them through the REST API.

*Applies to: Everpure (formerly Pure Storage) Pure1 Manage, SaaS (public REST API 1.x, documented through 1.7)*
</div>

## Before you begin

<!-- b1-p1 -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com), the Everpure Certified Pure1 Professional exam objectives, the official Pure1 REST API 1.7 specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)) and Everpure's Python client ([py-pure-client](https://github.com/PureStorage-OpenConnect/py-pure-client)). Pure1 Manage screens change often; check the in-product help for your view. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Array alert"
n_p: "Pure1"
n_n: "Notification"
n_api: "GET /alerts"
n_a -> n_p
n_p -> n_n
n_p -> n_api
```

## Facts

| Field | Values (REST API 1.7) |
|---|---|
| severity | `info`, `warning`, `critical`, `hidden` |
| state | `open`, `closing`, `closed` |

## Open Critical Alerts

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_alerts(filter="state='open' and severity='critical'")
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for a in r.items:
    print(a.arrays[0].name if getattr(a, 'arrays', None) else '', a.code, a.summary)
EOF
```

```text title="What to look for"
One line per open critical alert. UNKNOWN means the call failed, not that there are no alerts.
```

## Verify

- Every open critical alert has an owner
