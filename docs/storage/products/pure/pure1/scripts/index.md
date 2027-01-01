---
description: "Pure1 scripting with py-pure-client."
tags:
  - pure
---
# Pure1 — Scripts Reference

<div class="kb-summary">
Pure1 scripts with Everpure's Python client: the client signs the JWT and exchanges it for a token; examples list arrays, open alerts and security anomalies, and stop with UNKNOWN when a call fails.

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
n_k: "Private key"
n_c: "pure1.Client"
n_g: "get_arrays,\nget_alerts"
n_r: "Report"
n_k -> n_c
n_c -> n_g
n_g -> n_r
```

- Earlier versions of this page called a `/workloads` endpoint and anomaly fields that don't exist;
  anomalies are at `/assessment/security/anomalies`. They also built the JWT with claims Pure1
  doesn't use (`aud`, `sub`) and the wrong token type.
- `pip3 install py-pure-client`; the private key password is read from a hidden prompt into an
  environment variable the client reads.

## Security Anomalies

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_assessment_security_anomalies()
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for x in r.items:
    print(x)
EOF
```

```text title="What to look for"
Each anomaly Pure1 has detected. Treat a new one as a possible incident.
```

---

## See also

- [Pure1 — Overview](../../)
