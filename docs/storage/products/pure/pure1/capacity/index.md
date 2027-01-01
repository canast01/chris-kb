---
description: "Pure1 capacity monitoring and forecasting."
tags:
  - pure

---
# Pure1 — Capacity

<div class="kb-summary">
Pure1 capacity: the Capacity page and Planning page show usage, trends and forecasts; through the API, capacity comes from metrics and metrics history (times in milliseconds), not from the arrays endpoint.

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
n_m: "Metrics"
n_h: "Metrics history"
n_f: "Planning,\nforecast"
n_m -> n_h
n_h -> n_f
```

- Earlier versions of this page used a `fields=` parameter and array capacity fields that don't exist
  in the Pure1 API.

## Capacity in the API

| Need | Call |
|---|---|
| Which metrics exist | `get_metrics()` (`GET /api/1.7/metrics`) |
| Values over time | `get_metrics_history(...)` with `aggregation` (`avg` or `max`), `start_time`, `end_time`, `resolution` in milliseconds |

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_metrics()
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for m in r.items:
    if 'arrays' in (m.resource_types or []):
        print(m.name, m.unit)
EOF
```

```text title="What to look for"
The names of array metrics you can ask for with get_metrics_history.
```

## Verify

- Capacity trend and forecast are reviewed each month
