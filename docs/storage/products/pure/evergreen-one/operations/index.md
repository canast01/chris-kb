---
description: "Evergreen//One operations routine."
tags:
  - operations
  - pure

---
# Evergreen//One — Operations

<div class="kb-summary">
Running an Evergreen//One subscription: check usage against the reserve each week, watch on-demand use each quarter, keep Edge Services and upgrades current for the SLAs, and give notice early for growth.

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
n_w: "Weekly: usage vs reserve"
n_q: "Quarterly: on-demand"
n_y: "Before renewal:\n60 days notice"
n_w -> n_q
n_q -> n_y
```

## Routine

| When | Task |
|---|---|
| Weekly | Usage against reserve (below) |
| Quarterly | On-demand use (`average_on_demand`, `quarter_on_demand`) before the invoice |
| Ongoing | Edge Services on, upgrades current, systems at 80% or more |
| Before big growth | Tell Everpure 28 or 45 days ahead |
| Before term end | Decide on renewal; notice is due 60 days before |

## Usage Against Reserve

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
Each license's use as a percentage of the reserve. Above 100% is on-demand use; plan a reserve change
if it stays there. Questions: [FAQ](faq.md).
```

---

## See also

- [Architecture](../architecture/)
- [Cli Reference](../cli-reference/)
- [Integration](../architecture/integrations.md)
- [Learning Path](../learning-path/)
- [Lifecycle](../lifecycle/)
- [Scripts](../scripts/)
- [Security](../security/)
- [Standards](../standards/)
- [Troubleshooting](../troubleshooting/)
- [Vendor Support](../vendor-support/)
- [Evergreen//ONE — Overview](../)
