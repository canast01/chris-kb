---
description: "Pure1 lifecycle management: subscriptions, recommendations, planning and upgrades."
tags:
  - pure
---
# Pure1 — Lifecycle Management

<div class="kb-summary">
Lifecycle in Pure1: subscriptions, licenses and assets, appliance and subscription genealogy, proactive recommendations, the Planning page and simulations, orders, and self-service Purity upgrades.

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
n_s: "Subscriptions"
n_r: "Recommendations"
n_p: "Planning,\nsimulations"
n_u: "Self-service\nupgrades"
n_s -> n_r
n_r -> n_p
n_p -> n_u
```

- Earlier versions of this page described a v2 API and a key-rotation menu we couldn't verify; they've
  been removed. Tags are at `/arrays/tags` and subscriptions at `/subscriptions` in API 1.7.

## Lifecycle Views

| Need | Pure1 Manage | API 1.7 |
|---|---|---|
| Subscriptions | Subscriptions, subscription genealogy | `/subscriptions`, `/subscription-licenses`, `/subscription-assets` |
| Recommendations | Recommendations | `/recommendations` (hardware upgrade, license upgrade, support renewal) |
| Planning | Planning page, reserve-level simulations | `POST /arrays/simulations` |
| Support contracts | Assets | `/arrays/support-contracts` |
| Upgrades | Self-service upgrades | Through Pure1 Manage |

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_recommendations()
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for x in r.items:
    print(x.name)
EOF
```

```text title="What to look for"
Each open recommendation. Review them with the account team when planning.
```
