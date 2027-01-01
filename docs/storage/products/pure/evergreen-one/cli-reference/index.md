---
description: "Evergreen//One API reference: Pure1 subscription endpoints and fields."
tags:
  - pure

---
# Evergreen//One — API Reference

<div class="kb-summary">
Evergreen//One has no CLI of its own; the array CLIs belong to FlashArray and FlashBlade. Subscription data comes from the Pure1 REST API 1.7: subscriptions, subscription licenses (reservation, usage, on-demand), subscription assets and invoices.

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
n_s: "/subscriptions"
n_l: "/subscription-licenses"
n_a: "/subscription-assets"
n_s -> n_l
n_l -> n_a
```

- Earlier versions of this page used capacity fields and API paths that don't exist; the real fields
  are below.

## Endpoints (`/api/1.7`)

| Path | Key fields |
|---|---|
| `/subscriptions` | `service`, `status`, `start_date`, `expiration_date`, `subscription_term` |
| `/subscription-licenses` | `service_tier`, `reservation`, `usage` (last day), `average_on_demand` (quarter to date), `quarter_on_demand`, `add_on_slas` |
| `/subscription-assets` | `array`, `license`, `activation_date`, `end_of_life_date` |
| `/invoices` | Invoices |

`reservation`, `usage` and the on-demand fields each have a `data` value and a `unit`.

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
    print(l.name, l.service_tier, l.reservation.data, l.reservation.unit, l.usage.data, l.usage.unit)
EOF
```

```text title="What to look for"
Each license with its tier, reserve and last day's usage, with units.
```

---

## See also

- [Evergreen//ONE — Overview](../../)
