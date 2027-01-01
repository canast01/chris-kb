---
description: "Evergreen scripts using the Pure1 API."
tags:
  - pure

---
# Evergreen — Scripts

<div class="kb-summary">
Evergreen scripts with Everpure's Python client: list contracts ending within 180 days and renewal recommendations, reading the private key password from a hidden prompt.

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
n_c: "pure1.Client"
n_s: "Support contracts"
n_r: "Renewal report"
n_c -> n_s
n_s -> n_r
```

- Earlier versions of this page used fields and paths that don't exist.

## Contracts Ending Soon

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
Arrays marked RENEW SOON need a renewal decision; renewing is when Ever Modern applies.
```

## Renewal Recommendations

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
Renewal recommendations Pure1 has for your arrays.
```

---

## See also

- [Evergreen — Overview](../../)
