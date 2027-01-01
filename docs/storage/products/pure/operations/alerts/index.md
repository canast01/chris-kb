---
description: "Everpure alerts on FlashArray, FlashBlade and Pure1."
tags:
  - operations
  - pure

---
# Everpure Storage — Alerts

<div class="kb-summary">
Checking alerts across Everpure storage: on FlashArray run purealert list or call the REST API; on FlashBlade use the REST API; across the fleet use Pure1, where alerts have a severity (info, warning, critical, hidden) and a state (open, closing, closed).

*Applies to: Everpure (formerly Pure Storage) FlashArray, FlashBlade and Pure1*
</div>

## Before you begin

<!-- b1-ps -->
These shared pages point to the product sections, which were rewritten from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official REST API specifications. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_fa: "FlashArray"
n_p: "Pure1"
n_fb: "FlashBlade"
n_n: "Notifications"
n_fa -> n_p
n_fb -> n_p
n_p -> n_n
```

- Earlier versions of this page used a `purecli` CLI, a login file and FlashBlade alert commands
  that don't exist.

## Where to Check

| System | How |
|---|---|
| FlashArray | `purealert list`, or REST `GET /api/2.59/alerts` ([FlashArray Health Checks](../../flasharray/operations/health-checks.md)) |
| FlashBlade | REST `GET /api/2.31/alerts?filter=state='open'` ([FlashBlade Health Checks](../../flashblade/operations/health-checks.md)) |
| Fleet | Pure1 Manage alerts, or the Pure1 API ([Pure1 Alerts](../../pure1/alerts/index.md)) |

## Fleet View

```bash
read -rs PURE1_PRIVATE_KEY_PASSWORD
export PURE1_PRIVATE_KEY_PASSWORD PURE1_APP_ID=YOUR_APPLICATION_ID PURE1_PRIVATE_KEY_FILE=pure1-private.pem
python3 - <<'EOF'
from pypureclient import pure1
c = pure1.Client()  # reads PURE1_APP_ID, PURE1_PRIVATE_KEY_FILE, PURE1_PRIVATE_KEY_PASSWORD
r = c.get_alerts(filter="state='open'")
if r.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for a in r.items:
    print(a.severity, a.code, a.summary)
EOF
```

```text title="What to look for"
Every open alert across arrays that phone home, by severity. UNKNOWN means the call failed.
```

## Verify

- Every open critical alert has an owner

---

## See also

- [Pure Storage — Pure1](../pure1/)
- [Pure Storage — Support Cases](../support-cases/)
- [Pure Storage — Health Checks](../../flasharray/operations/health-checks/)
