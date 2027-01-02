---
description: "Evergreen troubleshooting."
tags:
  - pure
  - troubleshooting
search:
  boost: 1.5

---
# Evergreen — Troubleshooting

<div class="kb-summary">
Troubleshooting Evergreen issues: contract dates in Pure1, arrays not phoning home, missing renewal recommendations, and Flex usage questions; array faults go to the FlashArray and FlashBlade troubleshooting pages.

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
n_s: "Symptom"
n_p: "Pure1 data"
n_a: "Account team or TS"
n_s -> n_p
n_p -> n_a
```

## Checks

| Symptom | Check |
|---|---|
| Contract dates look wrong | `/arrays/support-contracts`; then the account team |
| Array not in Pure1 | Phone home |
| Flex use unclear | `/subscription-licenses` reservation and usage |
| Array fault | [FlashArray](../../flasharray/troubleshooting/common-issues.md), [FlashBlade](../../flashblade/troubleshooting/common-issues.md) |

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
Each array's contract end date.
```

---

## See also

- [Architecture](../architecture/)
- [Cli Reference](../operations/cli-reference.md)
- [Controller Upgrades](../controller-upgrades/)
- [Evergreen One](../../evergreen-one/index.md)
- [Integration](../architecture/integrations.md)
- [Learning Path](../learning-path/)
- [Lifecycle](../lifecycle/)
- [Operations](../operations/)
- [Scripts](../operations/scripts.md)
- [Security](../security/)
- [Standards](../standards/)
- [Vendor Support](../vendor-support/)
- [Evergreen — Overview](../)
