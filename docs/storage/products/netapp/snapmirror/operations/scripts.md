---
tags:
  - netapp
  - operations
description: "A read-only Python check for SnapMirror health, lag and missing relationships."
---
# SnapMirror — Scripts

<div class="kb-summary">
A read-only Python check for SnapMirror health, lag and missing relationships.

*Applies to: SnapMirror*
</div>
![SnapMirror — Scripts](../../../../../assets/storage-netapp-snapmirror-operations-scripts.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

---

## SnapMirror health check (Python)

This script reads every relationship from the **destination** cluster's REST API. It
**doesn't change anything**. It passed 91 checks using test data, but wasn't run on a real
cluster. The checks didn't cover real sign-in, certificates or network connections.

- **You set the limits:** use your own RPO for `SM_MAX_LAG_MINUTES`. Set `SM_EXPECTED` to
  the number of relationships you expect, so that a missing one is reported. Update it
  when you add or remove one.
- **One lag limit:** it applies to every async relationship, including vaults. If they
  need different limits, don't use one loose limit for all of them.
- **Sync relationships:** their state must be `in_sync`. The script doesn't check the
  Mediator, client access or your data.
- **Cloud and other policy types:** if it can't check something, it returns `UNKNOWN`.
- **Certificates:** checks stay on. If you use a private certificate authority (CA), set
  `ONTAP_CA_FILE` to its file.
- **Sign-in:** use a read-only account. Load the password from your vault, and don't type
  it in a command.

```python
#!/usr/bin/env python3
"""snapmirror_health.py - read-only SnapMirror check. Run it against the DESTINATION cluster.

Required: ONTAP_HOST, ONTAP_USER, ONTAP_PASSWORD (load them from your password vault)
          SM_MAX_LAG_MINUTES (your RPO) and SM_EXPECTED (how many relationships there should be)
Optional: ONTAP_CA_FILE (the CA file, if your cluster uses a private CA)
Exit codes: 0 = OK, 2 = problem found, 3 = UNKNOWN (don't treat it as healthy)
"""
import base64
import json
import os
import re
import ssl
import sys
import urllib.request

PATH = "/api/snapmirror/relationships"
FIELDS = "uuid,source.path,destination.path,state,healthy,lag_time,policy.type"
MAX_PAGES = 100


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # never send the password to another address


def lag_minutes(text):
    """Convert a duration such as P1DT2H3M4S to minutes. Return None if it isn't valid."""
    m = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", text) \
        if isinstance(text, str) and not text.endswith("T") else None
    if not m or not any(m.groups()):
        return None
    d, h, mins, s = (int(x or 0) for x in m.groups())
    return d * 1440 + h * 60 + mins + s / 60


def fetch_all(get):
    records, seen, url = [], set(), f"{PATH}?fields={FIELDS}&return_timeout=120"
    while url:
        if url in seen or len(seen) >= MAX_PAGES:
            raise ValueError("the list of pages repeats or is too long")
        if not url.startswith(PATH + "?"):
            raise ValueError("unexpected next-page address")
        seen.add(url)
        page = get(url)
        if not isinstance(page, dict) or not isinstance(page.get("records"), list) or "error" in page:
            raise ValueError("unexpected reply")
        records += page["records"]
        url = ((page.get("_links") or {}).get("next") or {}).get("href")
    return records


def check(records, max_lag, expected):
    problems, unknown, ids = [], [], set()
    for r in records:
        if not isinstance(r, dict) or not r.get("uuid") or r["uuid"] in ids:
            unknown.append("a record has a missing or repeated ID")
            continue
        ids.add(r["uuid"])
        name = (r.get("destination") or {}).get("path") or r["uuid"]
        kind, state, healthy = (r.get("policy") or {}).get("type"), r.get("state"), r.get("healthy")
        if healthy is False:
            problems.append(f"{name}: not healthy")
        elif healthy is not True:
            unknown.append(f"{name}: no health value")
        good = {"async": "snapmirrored", "sync": "in_sync"}.get(kind)
        if not state:
            unknown.append(f"{name}: no state")
        elif good is None:
            unknown.append(f"{name}: can't check policy type {kind}")
        elif state != good:
            problems.append(f"{name}: state is {state}, expected {good}")
        if kind == "async":
            lag = lag_minutes(r.get("lag_time"))
            if lag is None:
                unknown.append(f"{name}: lag is missing or can't be read")
            elif lag > max_lag:
                problems.append(f"{name}: lag is {lag:.0f} minutes, limit {max_lag}")
    if len(ids) < expected:
        problems.append(f"found {len(ids)} relationships, expected {expected}")
    elif len(ids) > expected:
        unknown.append(f"found {len(ids)} relationships, expected {expected}: update SM_EXPECTED")
    return problems, unknown


def main(get=None):
    try:
        host = os.environ["ONTAP_HOST"]
        max_lag, expected = int(os.environ["SM_MAX_LAG_MINUTES"]), int(os.environ["SM_EXPECTED"])
        if max_lag < 1 or expected < 1 or not re.fullmatch(r"[A-Za-z0-9.-]+", host):
            raise ValueError("check ONTAP_HOST, SM_MAX_LAG_MINUTES and SM_EXPECTED")
        if get is None:
            login = f"{os.environ['ONTAP_USER']}:{os.environ['ONTAP_PASSWORD']}".encode()
            headers = {"Authorization": "Basic " + base64.b64encode(login).decode(),
                       "Accept": "application/json"}
            context = ssl.create_default_context(cafile=os.environ.get("ONTAP_CA_FILE") or None)
            opener = urllib.request.build_opener(
                NoRedirect, urllib.request.HTTPSHandler(context=context))

            def get(url):
                req = urllib.request.Request(f"https://{host}{url}", headers=headers)
                with opener.open(req, timeout=150) as reply:
                    return json.load(reply)

        problems, unknown = check(fetch_all(get), max_lag, expected)
    except Exception as err:  # any failure means UNKNOWN, never OK
        print(f"UNKNOWN: the check didn't finish ({type(err).__name__}: {err})")
        return 3
    for text in problems:
        print("PROBLEM:", text)
    for text in unknown:
        print("UNKNOWN:", text)
    if problems:
        return 2
    if unknown:
        return 3
    print(f"OK: all {expected} relationships passed (async lag limit: {max_lag} minutes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

### Run the script

```bash
# Load ONTAP_USER and ONTAP_PASSWORD from your password vault first.
export ONTAP_HOST=dr-cluster.example.com
export SM_MAX_LAG_MINUTES=60
export SM_EXPECTED=12
python3 snapmirror_health.py
echo "Exit code: $?"
```

```text title="Example output (test data)"
OK: all 12 relationships passed (async lag limit: 60 minutes)
Exit code: 0
```

| Exit code | Meaning | What to do |
|---|---|---|
| 0 | Every expected relationship passed | No action |
| 2 | At least one problem, even if other data is missing | Check each `PROBLEM` and `UNKNOWN` line |
| 3 | UNKNOWN: the check failed, or data is missing | Check by hand. **Don't treat it as healthy** |

Source: [NetApp REST API](https://docs.netapp.com/us-en/ontap-restapi/get-snapmirror-relationships.html)

## Why there's no failover or resync script

The old failover script used `break -force` after a fixed 30-second wait, without checking
that transfers had finished. The old playbook could resync without a person checking which
copy was correct. **Don't use either one.** Use the [procedures](../procedures/), which
include these checks.

Don't use the old lag script either. In our tests it reported "healthy" when it got
**no results** or **no lag value**. It also turned off SSH host key checks and put the
password in a command.

---

## Verify

- Test each alert: use a very low lag limit, then an `SM_EXPECTED` that's too high
- Make sure your monitoring treats exit code 3 as a problem

---

## See also

- [Snapmirror — Procedures](../procedures/)
- [Snapmirror — CLI Reference](../cli-reference/)
- [Snapmirror — Health Checks](../health-checks/)
