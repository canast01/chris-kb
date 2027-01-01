---
description: "Evergreen//One scripts using py-pure-client and the Pure1 API."
tags:
  - pure

---
# Evergreen//One — Scripts

<div class="kb-summary">
Evergreen//One scripts read subscription data from the Pure1 REST API with Everpure's Python client: licenses with reserve and usage, on-demand use this quarter, and assets per license.

*Applies to: Everpure (formerly Pure Storage) Evergreen//One storage-as-a-service (Product Guide and Terms of Use as published in 2026)*
</div>

## Before you begin

<!-- b1-e1 -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen//One [Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html) and [Terms of Use](https://www.everpuredata.com/legal/evergreen-one-terms-of-use.html), Everpure's documentation at [support.everpuredata.com](https://support.everpuredata.com) and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence; terms change, so check the current guide. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_c: "pure1.Client"
n_l: "get_subscription_licenses"
n_r: "Report"
n_c -> n_l
n_l -> n_r
```

- Earlier versions of this page used capacity fields and API paths that don't exist.
- `pip3 install py-pure-client`; set up a Pure1 API application first.

## On-Demand This Quarter

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_subscription_licenses()
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for l in r.items:
    q = l.quarter_on_demand
    print(l.name, 'quarter on-demand:', q.data if q else 0, q.unit if q else '')
EOF
```

```text title="What to look for"
On-demand use for each license this quarter, the basis for the next quarterly invoice.
```

## Assets per License

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_subscription_assets()
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for a in r.items:
    print(a.license.name if a.license else '', a.array.name if a.array else '', a.activation_date)
EOF
```

```text title="What to look for"
Each array and the license it belongs to.
```

---

## See also

- [Evergreen//ONE — Overview](../../)
