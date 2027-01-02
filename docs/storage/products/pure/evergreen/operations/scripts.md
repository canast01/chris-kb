---
tags:
  - operations
  - pure
description: "List Evergreen contracts that end within 180 days, and the renewals that Pure1 recommends, with the Python client of Everpure."
---
# Evergreen — Scripts

<div class="kb-summary">
Which contracts end soon? Ask Pure1 with a short script.

*Applies to: Everpure (formerly Pure Storage) Evergreen//Forever, Foundation and Flex*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
k: "Your private key"
p: "Pure1"
l: "List of contracts"
r: "Ends within\n180 days:\nRENEW SOON"
k -> p -> l -> r
```
## Before you begin

- Register an application in Pure1, and install the client: [Setup](../../pure1/deploy/index.md)
- The script only **reads**
- It asks for the password of your private key, so the password isn't saved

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
Arrays with RENEW SOON. An array without an end date isn't marked: check it by hand.
```

Plan the renewal early: a new controller (*Ever Modern*) belongs to it.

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
The names of the renewals that Pure1 recommends. Nothing listed means no advice, not "no contract ends".
```

Scripts for the arrays: [FlashArray](../../flasharray/operations/scripts.md), [FlashBlade](../../flashblade/operations/scripts.md).

Sources: [Evergreen Program Description](https://www.everpuredata.com/legal/evergreen-program-description.html), Pure1 REST API 1.7. Your own contract counts first. Nothing was run on a real system.

## See also

- [CLI Reference](cli-reference.md)
- [Health Checks](health-checks.md)
- [Procedures](procedures.md)
