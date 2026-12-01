---
tags:
  - operations
  - security
description: "Automation scripts for Venafi cover certificate expiry reporting, automated renewal via VCert, discovery scan triggering, policy compliance reporting, and..."
---
# Venafi — Scripts

<div class="kb-summary">
Automation scripts for Venafi cover certificate expiry reporting, automated renewal via VCert, discovery scan triggering, policy compliance reporting, and ADCS template alignment checking.

*Applies to: Venafi TLS Protect*
</div>

 Scripts are maintained in PowerShell (Windows environments) and Python (cross-platform / Linux runners).

All scripts authenticate via API token (not username/password) and should store credentials in a secrets manager or environment variable — never hardcoded.

| Script | Language | Purpose |
|---|---|---|
| `venafi-expiry-report.py` | Python | List certificates that have expired or will expire within N days |
| `venafi-auto-renew.py` | Python | Trigger renewal for certificates past 80% validity via VCert |
| `venafi-discovery-trigger.ps1` | PowerShell | Initiate an Edge Proxy discovery scan via REST API |
| `venafi-policy-compliance.ps1` | PowerShell | Report certificates violating key algorithm or validity standards |
| `venafi-adcs-template-check.ps1` | PowerShell | Verify ADCS template assignments align with Venafi policy folder settings |

**Example: expiry report (Python)**

```python
#!/usr/bin/env python3
# venafi-expiry-report.py - list certificates that have expired or will expire soon
# Read-only. Uses the same API calls as the vcert tool. Test it on your version first.
# Set VENAFI_HOST (name only), VENAFI_TOKEN (from your vault) and WARN_DAYS (optional).
# For a private CA, set VENAFI_CA to its certificate file. Only checks what the token can see.
# Exit codes: 0 = none found, 2 = expired or expiring soon, 3 = UNKNOWN. Alert on 2 AND 3.

import csv
import json
import os
import re
import ssl
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

PAGE = 100


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # don't send the token to another address


def parse_date(text):
    """Read a date like 2026-12-31T23:59:59.0000000Z. It must include a time zone."""
    m = re.fullmatch(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.\d+)?(Z|[+-]\d\d:\d\d)", text)
    if not m:
        raise ValueError(f"unexpected date: {text!r}")
    return datetime.fromisoformat(m[1] + ("+00:00" if m[2] == "Z" else m[2]))


def get_all(host, token, opener):
    """Get every page, and make sure the number of certificates matches the total"""
    found, total = {}, None
    offset = 0
    while total is None or offset < total:
        query = urllib.parse.urlencode({"limit": PAGE, "offset": offset})
        request = urllib.request.Request(
            f"https://{host}/vedsdk/certificates/?{query}",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/json"})
        with opener.open(request, timeout=60) as reply:
            data = json.load(reply)
        rows, count = data["Certificates"], data["TotalCount"]
        if type(count) is not int or count < 1 or (total is not None and count != total):
            raise ValueError(f"unexpected total: {count!r}")
        if not rows:
            raise ValueError(f"only got {offset} of {count} certificates")
        total = count
        for row in rows:
            found[row["DN"]] = parse_date(row["X509"]["ValidTo"])
        offset += len(rows)
    if len(found) != total or offset != total:
        raise ValueError(f"got {len(found)} different certificates, but expected {total}")
    return found


def main():
    try:
        host, token = os.environ["VENAFI_HOST"], os.environ["VENAFI_TOKEN"]
        days = int(os.environ.get("WARN_DAYS", "30"))
        if not re.fullmatch(r"[A-Za-z0-9.-]+(:\d+)?", host) or not token or days < 1:
            raise ValueError("check VENAFI_HOST, VENAFI_TOKEN and WARN_DAYS")
        context = ssl.create_default_context(cafile=os.environ.get("VENAFI_CA"))
        opener = urllib.request.build_opener(
            urllib.request.HTTPSHandler(context=context), NoRedirect)
        found = get_all(host, token, opener)
        cutoff = datetime.now(timezone.utc) + timedelta(days=days)
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as e:
        print(f"UNKNOWN: {type(e).__name__}: {e}", file=sys.stderr)
        return 3

    soon = sorted((end, dn) for dn, end in found.items() if end <= cutoff)
    writer = csv.writer(sys.stdout)
    writer.writerow(["ValidTo", "DN"])
    writer.writerows((end.isoformat(), dn) for end, dn in soon)
    print(f"Checked {len(found)}; expired or within {days} days: {len(soon)}", file=sys.stderr)
    return 2 if soon else 0


if __name__ == "__main__":
    sys.exit(main())
```


```d2
direction: down

verify: "Verify" {shape: rectangle}

```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [Venafi — Procedures](../procedures/)
- [Venafi — Health Checks](../health-checks/)
- [Venafi — CLI Reference](../cli-reference/)
- [Venafi — Backup and Restore](../backup-restore/)
- [Venafi — Install and Upgrade](../install-upgrade/)
- [Venafi — Common Issues](../../troubleshooting/common-issues/)
