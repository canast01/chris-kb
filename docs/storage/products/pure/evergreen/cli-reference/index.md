---
description: "Evergreen API reference: Pure1 endpoints for contracts and subscriptions."
tags:
  - pure

---
# Evergreen — API Reference

<div class="kb-summary">
Evergreen has no CLI of its own. Subscription and contract data come from the Pure1 REST API 1.7: support contracts per array, subscriptions (including Evergreen//Flex), licenses, assets and renewal recommendations.

*Applies to: Everpure (formerly Pure Storage) Evergreen//Forever, Evergreen//Foundation and Evergreen//Flex subscriptions (program terms as published in 2026)*
</div>

## Before you begin

<!-- b1-eg -->
Facts come from Everpure's (formerly Pure Storage) public Evergreen pages: the [Evergreen Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html), the [Evergreen//Forever subscription page](https://www.everpuredata.com/products/evergreen-staas/forever/subscriptions.html), Everpure's Evergreen//Flex FAQ, and the Pure1 REST API 1.7 specification. Your own contract and quote take precedence. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_c: "/arrays/support-contracts"
n_s: "/subscriptions"
n_r: "/recommendations"
n_c -> n_s
n_s -> n_r
```

- Earlier versions of this page used a CLI, a login file, fields and API paths that don't exist.

## Endpoints (`/api/1.7`)

| Path | Key fields |
|---|---|
| `/arrays/support-contracts` | `resource` (array), `start_date`, `end_date` |
| `/subscriptions` | `service` (for example `Evergreen//Flex`), `status`, `start_date`, `expiration_date` |
| `/subscription-licenses` | `reservation`, `usage`, `average_on_demand` |
| `/recommendations/support-contract-renewal` | Renewal recommendations |

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
import time
now = int(time.time() * 1000); soon = now + 180 * 24 * 3600 * 1000
r = c.get_arrays_support_contracts()
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for x in r.items:
    flag = 'RENEW SOON' if x.end_date and x.end_date < soon else ''
    print(x.resource.name if x.resource else '', x.end_date, flag)
EOF
```

```text title="What to look for"
Arrays whose contract ends within 180 days are marked RENEW SOON.
```

---

## See also

- [Evergreen — Overview](../../)
