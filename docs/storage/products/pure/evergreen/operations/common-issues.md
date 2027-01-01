---
description: "Evergreen operational issues."
tags:
  - operations
  - pure

---
# Evergreen — Operational Issues

<div class="kb-summary">
Common Evergreen problems: a missed renewal (no Ever Modern upgrade), arrays missing from Pure1 (phone home), unclear trade-in credits (Ever Agile, Capacity Consolidation), and Flex use above the reserve.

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
n_c: "Check"
n_a: "Account team"
n_s -> n_c
n_c -> n_a
```

- Earlier versions of this page showed sample output with a tier name that doesn't exist.

## Issues

| Symptom | Check |
|---|---|
| No Ever Modern upgrade offered | Has the subscription been renewed for another 3 years? |
| Array missing from Pure1 | Phone home on the array |
| Credit amount unclear | Ever Agile and Capacity Consolidation terms in the Program Description |
| Flex charges higher than expected | Use above the reserve is on-demand |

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
Contract end dates; an expired contract explains missing benefits.
```

---

## See also

- [Evergreen — Backup & Restore](backup-restore.md)
- [Evergreen — CLI Reference](cli-reference.md)
- [Evergreen — Health Checks](health-checks.md)
- [Evergreen — Operations](index.md)
- [Evergreen — Architecture](../../architecture/)
- [Pure Storage Evergreen Security](../../security/)
- [Pure Storage Evergreen Troubleshooting](../../troubleshooting/)
