---
tags:
  - dell
  - operations
description: "A read-only Dell AIOps health check that reports missing, incomplete or out-of-date data as UNKNOWN."
---
# Dell Apex STaaS — Scripts

<div class="kb-summary">
A read-only Dell AIOps health check that reports missing, incomplete or out-of-date data as UNKNOWN.

*Applies to: APEX Storage-as-a-Service*
</div>
![Dell Apex STaaS — Scripts](../../../../../assets/storage-dell-apex-storage-as-a-service-operations-scripts.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Agreement:** check your Dell agreement for who does each task, and for response times
- **Changes:** get approval before you change firewalls, hosts or storage

---

## AIOps Health Check

This script reads system health from Dell AIOps and changes nothing. It isn't an APEX
billing or capacity report. See [what the API covers](../cli-reference/).

It was tested with fake replies and a local test server. **It wasn't run against Dell's
real API, and the tests didn't cover certificate checks.** Try it with a low-access API
key first, and compare the results with the Dell AIOps portal.

```python
#!/usr/bin/env python3
# aiops_health.py - read-only health check for systems in Dell AIOps (formerly CloudIQ)
# Based on Dell's AIOps REST API guide, version 1.1.0. It does not read APEX billing,
# subscription, or committed and burst capacity data: the guide doesn't cover them.
# Set AIOPS_CLIENT_ID and AIOPS_CLIENT_SECRET from a password vault.
# Optional: AIOPS_MAX_AGE_HOURS (default 24; choose a limit that suits your site).
# Exit codes: 0 = all Good, 2 = a system is not Good, 3 = UNKNOWN (check it by hand)

import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

HOST = "https://aiops.apis.dell.com"
TOKEN_URL = HOST + "/auth/oauth/v2/token"
SYSTEMS_URL = HOST + "/aiops/public/rest/v1/systems"  # if this is not every system: UNKNOWN


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # never send the secret or token to another address


def call(request):
    opener = urllib.request.build_opener(NoRedirect)  # certificate checks stay on
    with opener.open(request, timeout=30) as reply:
        return json.load(reply)


def fetch(client_id, secret):
    form = urllib.parse.urlencode({
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": secret,
    }).encode()
    token = call(urllib.request.Request(TOKEN_URL, data=form, method="POST"))["access_token"]
    if not isinstance(token, str) or not token:
        raise ValueError("no access token in the reply")
    return call(urllib.request.Request(SYSTEMS_URL, headers={
        "Authorization": "Bearer " + token, "Accept": "application/json"}))


def check(data, now, max_age):
    """Return (problems, unknowns, number of systems)."""
    if not isinstance(data, dict):
        return [], ["the reply has no system list (it may be empty)"], 0
    systems, paging = data.get("results"), data.get("paging")
    total = paging.get("total_instances") if isinstance(paging, dict) else None
    if not isinstance(systems, list) or type(total) is not int:
        return [], ["the reply has no system list or total"], 0
    if not systems:
        return [], ["no systems were returned"], 0

    problems, unknowns, ids = [], [], set()
    for item in systems:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"]:
            unknowns.append("a system has no ID")
            continue
        name = str(item.get("object_name") or item["id"])
        if item["id"] in ids:
            unknowns.append(f"{name}: listed more than once")
        ids.add(item["id"])

        state = item.get("health_state")
        if not isinstance(state, str) or not state.strip():
            unknowns.append(f"{name}: no health state")
        elif state.strip().lower() != "good":
            problems.append(f"{name}: {state} (score {item.get('health_score', 'not given')})")

        try:
            seen = datetime.fromisoformat(item["last_contact_timestamp"].replace("Z", "+00:00"))
            age = now - seen
        except (KeyError, AttributeError, TypeError, ValueError):
            unknowns.append(f"{name}: last contact time is missing or unreadable")
            continue
        if age > max_age:
            unknowns.append(f"{name}: last contact was {seen.isoformat()}")
        elif age < -timedelta(minutes=5):
            unknowns.append(f"{name}: last contact is in the future, so check the clocks")

    if len(ids) != total:
        unknowns.append(f"got {len(ids)} different systems, but Dell AIOps reports {total}")
    return problems, unknowns, len(ids)


def main():
    client_id = os.environ.get("AIOPS_CLIENT_ID")
    secret = os.environ.get("AIOPS_CLIENT_SECRET")
    if not client_id or not secret:
        print("UNKNOWN: set AIOPS_CLIENT_ID and AIOPS_CLIENT_SECRET")
        return 3
    try:
        hours = float(os.environ.get("AIOPS_MAX_AGE_HOURS", "24"))
        if not 0 < hours <= 8760:
            raise ValueError("AIOPS_MAX_AGE_HOURS must be more than 0 and at most 8760")
        data = fetch(client_id, secret)
        problems, unknowns, count = check(data, datetime.now(timezone.utc), timedelta(hours=hours))
    except Exception as error:  # any failure must end as UNKNOWN, never as healthy
        print(f"UNKNOWN: {type(error).__name__}: {error}")
        return 3

    for text in problems:
        print("PROBLEM:", text)
    for text in unknowns:
        print("UNKNOWN:", text)
    if problems:
        return 2
    if unknowns:
        return 3
    print(f"OK: all {count} systems are Good and reported recently")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

### How to run it

1. Install a supported version of Python 3. No other packages are needed.
2. Save the code as `aiops_health.py`.
3. Create an API key in Dell AIOps under **Admin / Integrations / API**, and keep it in
   a password vault. Wait 5 to 10 minutes before you use it.
4. Load the two settings from the vault, then run the script.

```bash
# Load AIOPS_CLIENT_ID and AIOPS_CLIENT_SECRET from your password vault first.
# Don't type the secret in a command: it can be saved in your shell history.
python3 aiops_health.py
echo "Exit code: $?"
```

```text title="Example output (test data)"
OK: all 2 systems are Good and reported recently
Exit code: 0
```

| Exit code | Meaning | What to do |
|---|---|---|
| 0 | Every system was returned, reported recently and is "Good" | No action |
| 2 | At least one system isn't "Good" | Check it in Dell AIOps and contact Dell if needed |
| 3 | UNKNOWN: an error, or data that's missing, incomplete, repeated or out of date | Check by hand. **Don't treat it as healthy** |

If a system isn't "Good" **and** some data is missing, the script returns 2 and lists
both. Make your monitoring tool alert on 2 **and** 3.

`AIOPS_MAX_AGE_HOURS` sets how old the last contact can be. The default of 24 hours is
this site's choice, not a Dell limit. The script makes one request. If that doesn't
return every system, it reports UNKNOWN.

---

## See also

- [Apex Storage As A Service — Procedures](../procedures/)
- [Apex Storage As A Service — CLI Reference](../cli-reference/)
- [Apex Storage As A Service — Health Checks](../health-checks/)
