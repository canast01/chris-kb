---
description: "Evergreen lifecycle: renewal, Ever Modern, trade-ins and tracking."
tags:
  - pure

---
# Evergreen — Lifecycle

<div class="kb-summary">
The Evergreen lifecycle: buy the array with a subscription, renew every 3 years to receive Ever Modern upgrades (every 6 years for the //E family), use Ever Agile or Capacity Consolidation trade-in credits when changing, and track renewals in Pure1.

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
n_b: "Buy + subscribe"
n_r: "Renew (3 years)"
n_m: "Ever Modern upgrade"
n_b -> n_r
n_r -> n_m
n_m -> n_r
```

- Earlier versions of this page called Evergreen//Flex a lease; with Flex you own the hardware.

## Stages

| Stage | What happens |
|---|---|
| Purchase | Buy the array and the Evergreen subscription |
| Renewal | Renew for 3 more years to get Ever Modern controllers or blades |
| Change | Ever Agile or Capacity Consolidation trade-in credits |
| Flex | Raise the reserve any time, within the capacity you bought |

Source: [Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html).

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
    print(x.resource.name if x.resource else '', x.start_date, x.end_date)
EOF
```

```text title="What to look for"
Each array's contract start and end (milliseconds since 1970). Plan renewal and Ever Modern before the end.
```
