---
description: "Evergreen procedures."
tags:
  - operations
  - pure

---
# Evergreen — Procedures

<div class="kb-summary">
Evergreen procedures: prepare a renewal, plan an Ever Modern upgrade, request a trade-in credit, raise a Flex reserve, and report contracts from Pure1.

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
n_r: "Renewal"
n_m: "Ever Modern"
n_t: "Trade-in"
n_f: "Flex reserve"
n_r -> n_m
n_m -> n_t
n_t -> n_f
```

- Earlier versions of this page held array procedures, now on the FlashArray and FlashBlade pages.

## Procedures

| Task | Steps |
|---|---|
| Renewal | Run the contract report; contact the account team well before the end date |
| Ever Modern | After renewal, plan the upgrade window with Everpure ([Controller Upgrades](../controller-upgrades/index.md)) |
| Trade-in | Ask the account team about Ever Agile or Capacity Consolidation credit |
| Flex reserve | Ask to raise the reserve when use stays above it |

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_recommendations_support_contract_renewal()
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for x in r.items:
    print(x.name)
EOF
```

```text title="What to look for"
Renewal recommendations to discuss with the account team.
```

---

## Verify

- The account team has confirmed each request in writing, and the contract report shows the new dates

## See also

- [Evergreen — Health Checks](../health-checks/)
- [Evergreen — CLI Reference](../cli-reference/)
