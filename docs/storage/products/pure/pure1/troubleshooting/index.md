---
description: "Pure1 troubleshooting."
tags:
  - pure
  - troubleshooting
search:
  boost: 1.5
---
# Pure1 — Troubleshooting

<div class="kb-summary">
Troubleshooting Pure1: an array with stale data (phone home, proxy), API token errors (Application ID, key, clock), missing VM Analytics data (collector, vCenter access) and users without access (IAM roles).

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
n_s: "Symptom"
n_c: "Check"
n_f: "Fix"
n_s -> n_c
n_c -> n_f
```

## Common Problems

| Symptom | Check |
|---|---|
| Array data is stale | Phone home and proxy on the array |
| Token request fails | Application ID, matching private key, system clock |
| No VM data | Collector running, vCenter account, phone home |
| User can't see arrays | Everpure IAM role |

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_arrays()
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
print(len(list(r.items)), 'arrays visible')
EOF
```

```text title="What to look for"
The number of arrays this API application can see. UNKNOWN means authentication or the call failed.
```

---

## See also

- [Alerts](../alerts/)
- [Architecture](../architecture/)
- [Capacity](../capacity/)
- [Cli Reference](../cli-reference/)
- [Deploy](../deploy/)
- [Design Standards](../architecture/design-standards.md)
- [Health](../health/)
- [Integration](../architecture/integrations.md)
- [Learning Path](../learning-path/)
- [Lifecycle](../lifecycle/)
- [Operations](../operations/)
- [Performance](../performance/)
- [Scripts](../scripts/)
- [Security](../security/)
- [Support](../support/)
- [Vendor Support](../vendor-support/)
- [Pure1 — Overview](../)
