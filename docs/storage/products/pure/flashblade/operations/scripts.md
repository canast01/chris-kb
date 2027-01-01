---
description: "FlashBlade scripting with py-pure-client and REST 2.x."
tags:
  - operations
  - pure

---
# FlashBlade — Scripts

<div class="kb-summary">
Scripting FlashBlade with the REST API 2.x and Everpure's Python client: a read-only check that reads the API token from a prompt and treats failed calls as UNKNOWN.

*Applies to: Everpure (formerly Pure Storage) FlashBlade, Purity//FB 4.x (documented through 4.8.6; management REST API 2.x)*
</div>

## Before you begin

<!-- b1-fb -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashBlade REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FB user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_t: "Token prompt"
n_c: "flashblade.Client"
n_g: "get_alerts,\nget_file_systems"
n_r: "Report"
n_t -> n_c
n_c -> n_g
n_g -> n_r
```

- `pip3 install py-pure-client`; use a read-only admin's API token.

## Read-Only Check

```bash
python3 - <<'EOF'
import getpass
from pypureclient import flashblade
c = flashblade.Client(target='fb01.example.local', api_token=getpass.getpass('API token: '))
alerts = c.get_alerts(filter="state='open'")
fs = c.get_file_systems()
if alerts.status_code != 200 or fs.status_code != 200:
    raise SystemExit('UNKNOWN: API call failed')
for a in alerts.items:
    print(a.severity, a.summary)
print('file systems:', len(list(fs.items)))
EOF
```

```text title="What to look for"
One line per open alert, then the number of file systems. UNKNOWN means a call failed.
```

## Verify

- The script prints UNKNOWN when the array can't be reached

---

## See also

- [FlashBlade — Procedures](../procedures/)
- [FlashBlade — CLI Reference](../cli-reference/)
- [FlashBlade — Health Checks](../health-checks/)
