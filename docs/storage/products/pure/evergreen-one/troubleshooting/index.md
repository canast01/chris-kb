---
description: "Evergreen//One troubleshooting."
tags:
  - pure
  - troubleshooting
search:
  boost: 1.5

---
# Evergreen//One — Troubleshooting

<div class="kb-summary">
Evergreen//One problems and checks: an unexpected on-demand charge (usage above reserve), usage not updating (telemetry, Edge Services), performance below guarantee (tier, utilization, Overdrive), and SLA claims (conditions and reports).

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
n_s: "Symptom"
n_c: "Check"
n_e: "Everpure or\naccount team"
n_s -> n_c
n_c -> n_e
```

## Problems

| Symptom | Check |
|---|---|
| On-demand charge higher than expected | Usage against reserve each day this quarter |
| Usage not updating in Pure1 | Telemetry and Edge Services on each array |
| Performance below guarantee | Tier density x the higher of reserve or used capacity; systems at 80% or more |
| SLA remedy refused | Overdrive in use, or an SLA condition not met |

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
    res, use = l.reservation.data, l.usage.data
    pct = 100 * use / res if res else 0
    print(f'{l.name} {l.service_tier}: usage {use} of reserve {res} {l.reservation.unit} ({pct:.0f}%)')
EOF
```

```text title="What to look for"
Use above 100% of the reserve explains on-demand charges.
```

---

## See also

- [Architecture](../architecture/)
- [Cli Reference](../cli-reference/)
- [Integration](../architecture/integrations.md)
- [Learning Path](../learning-path/)
- [Lifecycle](../lifecycle/)
- [Operations](../operations/)
- [Scripts](../scripts/)
- [Security](../security/)
- [Standards](../standards/)
- [Vendor Support](../vendor-support/)
- [Evergreen//ONE — Overview](../)
