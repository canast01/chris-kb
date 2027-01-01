---
description: "Pure1 performance monitoring."
tags:
  - pure

---
# Pure1 — Performance

<div class="kb-summary">
Pure1 performance views and metrics: the Performance page, analytics pages and VM Analytics; through the API, list metrics and read history with avg or max aggregation over a millisecond time window.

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
n_m: "/metrics"
n_h: "/metrics/history"
n_a: "Analysis"
n_m -> n_h
n_h -> n_a
```

## Metrics History

`get_metrics_history` needs `aggregation` (`avg` or `max`; latency averages are weighted by IOPS),
`start_time`, `end_time` and `resolution` (all in milliseconds), a metric name and the resources.

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
import time
end = int(time.time() * 1000); start = end - 24 * 3600 * 1000
m = input('Metric name (from get_metrics): ')
r = c.get_metrics_history(aggregation='avg', start_time=start, end_time=end, resolution=3600000,
                          names=[m], resource_names=[input('Array name: ')])
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for s in r.items:
    print(s.name, len(s.data or []), 'points')
EOF
```

```text title="What to look for"
About 24 hourly points for the last day. Fewer points can mean the array isn't phoning home.
```

## Verify

- Trends match what users report
