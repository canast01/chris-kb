---
description: "Pure1 support: cases, contracts and phone home."
tags:
  - pure

---
# Pure1 — Support

<div class="kb-summary">
Getting support through Pure1: open and track cases in the Support Center, check support contracts, and keep phone home on so Everpure has your logs.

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
n_p: "Phone home"
n_c: "Support Center\ncase"
n_e: "Everpure TS"
n_p -> n_c
n_c -> n_e
```

## Support

| Need | Where |
|---|---|
| Open or track a case | Pure1 Manage Support Center |
| Contract dates | `/arrays/support-contracts` |
| Logs | Phone home on each array |

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_arrays_support_contracts()
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for x in r.items:
    print(x)
EOF
```

```text title="What to look for"
Each array's support contract dates.
```
