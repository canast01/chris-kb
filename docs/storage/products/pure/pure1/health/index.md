---
description: "Pure1 array health checks."
tags:
  - pure

---
# Pure1 — Array Health

<div class="kb-summary">
Checking array health in Pure1: open alerts, hardware and drives, protection status and assessments, in Pure1 Manage or through the REST API.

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
n_a: "Alerts"
n_h: "Hardware,\ndrives"
n_p: "Protection"
n_s: "Assessments"
n_a -> n_h
n_h -> n_p
n_p -> n_s
```

## Run This Routine

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_alerts(filter="state='open'")
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for a in r.items:
    print(a.severity, a.code, a.summary)
d = c.get_drives()
if d.status_code == 200:
    print('drives not healthy:', [x.name for x in d.items if x.status not in ('healthy', 'empty')])
EOF
```

```text title="What to look for"
Open alerts by severity, then any drive that isn't healthy (empty slots are skipped). UNKNOWN means the call failed.
```

## Verify

- Every open alert has an owner, and no drive is unhealthy
