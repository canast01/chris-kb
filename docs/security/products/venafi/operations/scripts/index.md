---
tags:
  - operations
  - security
description: "A tested read-only Python script that lists Venafi certificates that have ended or will end soon, and how to run it from monitoring."
---
# Venafi — Scripts

<div class="kb-summary">
A script that lists the certificates that end soon.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
v: "Password vault"
s: "Script"
f: "Venafi API"
m: "Monitoring"
v -> s: "token"
s -> f: "reads the list"
s -> m: "0, 2 or 3"
```

## Before you begin

- **Access:** a service account with *View* and *Read* on the folders to check, and a token with the scope `certificate`
- **Changes:** nothing. The script only reads
- **Names:** replace anything in `<angle_brackets>` with your own value

## Expiry Report

It was tested with made-up answers, and not with a real Venafi. Test it on your version first.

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

## Run It

```bash
export VENAFI_HOST='<venafi_server>'
export VENAFI_CA='<path_to_your_ca.pem>'
export WARN_DAYS=30
read -rs VENAFI_TOKEN && export VENAFI_TOKEN

python3 venafi-expiry-report.py > expiring.csv
echo "Exit code: $?"
```

| Exit code | Meaning | Alert? |
|---|---|---|
| 0 | Nothing ends soon | No |
| 2 | At least one certificate has ended or ends soon | **Yes** |
| 3 | The check didn't work, so you don't know | **Yes** |

- The script only sees what the token may see. **Look at the number of checked certificates**, and compare it with the web page
- `expiring.csv` shows your server names. Keep it private
- In a scheduled job, read the token from a password vault. Don't write it in the script
- An access token ends after 90 days by default. The script then gives 3

## Other Jobs

We removed four scripts from the old list, because they never existed. Venafi does these jobs itself:

| Job | Use this |
|---|---|
| Renew automatically | [Renewal on the folder](../procedures/index.md#renew-a-certificate), or `vcert renew` |
| Start a network scan | [A job with a schedule](../procedures/index.md#find-certificates-on-the-network) |
| Find weak keys | The risk filter in the inventory |

## See also

- [vcert commands](../cli-reference/index.md)
- [Tokens](../../security/authentication/index.md#tokens)
- [Health checks](../health-checks/index.md)
