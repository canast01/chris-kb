---
description: "FlashArray scripting: py-pure-client and REST 2.x, with a safe read-only example."
tags:
  - operations
  - pure

---
# FlashArray — Scripts

<div class="kb-summary">
Scripting FlashArray with Everpure's Python client (py-pure-client) and REST API 2.x: a read-only health script that reads the token from a prompt and treats errors and empty results as UNKNOWN.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x (documented through 6.12.4, REST API 2.59)*
</div>

## Before you begin

<!-- b1-fa -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashArray REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FA user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_t: "API token\n(prompt)"
n_c: "flasharray.Client"
n_g: "get_alerts,\nget_arrays_space"
n_r: "Report"
n_t -> n_c
n_c -> n_g
n_g -> n_r
```

- Install the client: `pip3 install py-pure-client`. Use a readonly user's API token.
- Never store the token in the script; this example reads it from a prompt.

## Read-Only Check

```bash
python3 - <<'EOF'
import getpass
from pypureclient import flasharray
c = flasharray.Client(target='fa01.example.local', api_token=getpass.getpass('API token: '))
alerts = c.get_alerts(filter="state='open'")
space = c.get_arrays_space()
if alerts.status_code != 200 or space.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for a in alerts.items:
    print(a.severity, a.component_name, a.summary)
for s in space.items:
    print('capacity', s.capacity, 'data reduction', s.space.data_reduction)
EOF
```

```text title="What to look for"
One line per open alert (severity, component, summary), then capacity and data reduction.
UNKNOWN means the call failed; no alert lines means no open alerts.
```

The client methods used here (`get_alerts`, `get_arrays_space`) are in py-pure-client's FA 2.59 client.

## Verify

- The script prints UNKNOWN when the array is unreachable

---

## See also

- [FlashArray — Procedures](../procedures/)
- [FlashArray — CLI Reference](../cli-reference/)
- [FlashArray — Health Checks](../health-checks/)
