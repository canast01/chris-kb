---
description: "Pure1 API quick reference: token exchange and the main REST 1.7 paths."
tags:
  - pure
---
# Pure1 — CLI and API Reference

<div class="kb-summary">
Pure1 has no CLI. Automation uses the REST API 1.x: exchange a signed JWT for an access token at /oauth2/1.0/token, then call /api/1.7 paths; Everpure's Python client does the token exchange for you.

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
n_j: "Signed JWT"
n_t: "/oauth2/1.0/token"
n_a: "/api/1.7/..."
n_j -> n_t
n_t -> n_a
```

- Earlier versions of this page used a `fields=` parameter and array capacity fields that don't
  exist, and a wrong subject token type.

## Token Exchange

| Field | Value ([spec](https://github.com/PureStorage-OpenConnect/swagger)) |
|---|---|
| `grant_type` | `urn:ietf:params:oauth:grant-type:token-exchange` |
| `subject_token_type` | `urn:ietf:params:oauth:token-type:jwt` |
| `subject_token` | JWT signed (RS256) with your private key; claims `iss` (Application ID), `iat`, `exp` |

The spec describes `iat` and `exp` in milliseconds, but Everpure's own Python client sends seconds.
Use the client rather than building the JWT by hand.

## Main Paths (`/api/1.7`)

| Area | Paths |
|---|---|
| Inventory | `/arrays`, `/arrays/tags`, `/arrays/support-contracts`, `/fleets`, `/topology-groups` |
| Health | `/alerts`, `/audits`, `/hardware`, `/drives` |
| Metrics | `/metrics`, `/metrics/history` |
| Security | `/assessment/security/anomalies`, `/assessment/security/cves`, `/assessment/security/insights/arrays` |
| Lifecycle | `/subscriptions`, `/subscription-licenses`, `/subscription-assets`, `/recommendations`, `/invoices` |
| Planning | `POST /arrays/simulations` |

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_arrays()
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for a in r.items:
    print(a.name, a.model, a.version)
EOF
```

```text title="What to look for"
Each array with its model and Purity version.
```

---

## See also

- [Pure1 — Overview](../../)
