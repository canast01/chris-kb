---
description: "Evergreen//One lifecycle: billing, growth, notice and renewal from the Terms of Use and Product Guide."
tags:
  - pure

---
# Evergreen//One — Lifecycle

<div class="kb-summary">
The Evergreen//One contract lifecycle: reserve billed in advance, on-demand billed quarterly in arrears, 25% buffer for forecast growth up to 1 PiB, 28 or 45 days' notice for unforecast growth, and automatic renewal unless you give 60 days' notice.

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
n_s: "Start"
n_b: "Billing:\nreserve + on-demand"
n_g: "Growth,\nnotice"
n_r: "Renewal"
n_s -> n_b
n_b -> n_g
n_g -> n_r
```

- Earlier versions of this page said burst use is billed monthly, that 30 days' notice is needed,
  and that terms are typically 3 to 5 years. The terms below replace those.

## Billing

| Charge | How it's billed |
|---|---|
| Reserve | In advance, monthly, quarterly or yearly, at the reserve rate |
| On-demand | In arrears each calendar quarter, on average daily use above the reserve |

## Growth

| Case | Rule |
|---|---|
| Forecast growth | Buffer of 25% (of the higher of reserve or Effective Used Capacity), up to 1 PiB |
| Unforecast growth | Tell Everpure 28 or 45 days ahead, depending on your contract's lead time |

## Renewal

Subscriptions renew automatically for 36 months at Everpure's then-current rates (no more than 20%
above the previous term) unless you give written notice at least 60 days before the end. Check your
own contract.

Sources: [Terms of Use](https://www.everpuredata.com/legal/evergreen-one-terms-of-use.html), [Product Guide](https://www.everpuredata.com/legal/evergreen-one-product-guide.html).

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_subscriptions()
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for s in r.items:
    print(s.name, s.service, s.status, s.expiration_date)
EOF
```

```text title="What to look for"
Each subscription with its expiration date (milliseconds since 1970). Set a reminder 60 days or more
before it.
```
