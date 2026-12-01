---
tags:
  - operations
  - san
---
# Brocade SANnav — Operations Scripts

*Applies to: Brocade FOS 9.x*
![Brocade SANnav — Operations Scripts](../../../../assets/san-brocade-sannav-operations-scripts.svg)

```python
#!/usr/bin/env python3
# sannav_api.py - shared code for the scripts below (keep them in the same folder)
# Based on the SANnav 3.0.1 REST API. Check the API guide for your version.
# Set SANNAV_HOST (name only), SANNAV_USER and SANNAV_PASS.
# If SANnav uses a private CA, set SANNAV_CA to its certificate file. Never turn off
# certificate checks: the login sends your password.

import json
import os
import ssl
import urllib.parse
import urllib.request


class SannavError(Exception):
    """SANnav could not be checked"""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # don't send the login details to another address


class Sannav:
    def __enter__(self):
        self.base = f"https://{os.environ['SANNAV_HOST']}/external-api/v1"
        context = ssl.create_default_context(cafile=os.environ.get("SANNAV_CA"))
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPSHandler(context=context), NoRedirect)
        self.session = None
        reply = self.call("POST", "/login/", headers={
            "username": os.environ["SANNAV_USER"], "password": os.environ["SANNAV_PASS"]})
        if not isinstance(reply, dict) or not reply.get("sessionId"):
            raise SannavError("login did not return a session ID")
        self.session = reply["sessionId"]
        return self

    def __exit__(self, *exc):
        try:
            self.call("POST", "/logout/", want_json=False)
        except SannavError as e:
            print(f"WARNING: logout failed: {e}")

    def call(self, method, path, params=None, body=None, headers=None, want_json=True):
        url = self.base + path + ("?" + urllib.parse.urlencode(params) if params else "")
        all_headers = {"Accept": "application/json", "Content-Type": "application/json",
                       **(headers or {})}
        if self.session:
            all_headers["Authorization"] = self.session
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(url, data=data, method=method, headers=all_headers)
        try:
            with self.opener.open(request, timeout=60) as reply:
                return json.load(reply) if want_json else None
        except (OSError, ValueError) as e:
            raise SannavError(f"{method} {path} failed: {e}") from e

    def get_all(self, path, key):
        """Get every page. Stop with an error if the list would be incomplete."""
        items, start = [], 0
        while True:
            page = self.call("GET", path, {"startIndex": start, "numOfRecords": 1000,
                                           "basicOnly": 0})
            if not isinstance(page, dict) or not isinstance(page.get(key), list):
                raise SannavError(f"no '{key}' list in the reply")
            items += page[key]
            if not page.get("numOfEntitiesNotReturned"):
                return items
            following = page.get("startIndexToUse")
            if not isinstance(following, int) or following <= start:
                raise SannavError("could not get the next page")
            start = following
```


```python
#!/usr/bin/env python3
# sannav-offline-ports.py - list ports that aren't online, as CSV
# Includes unused ports too: compare the list with the ports you expect to be in use.
# Exit codes: 0 = list complete, 3 = UNKNOWN (could not check)

import csv
import sys

from sannav_api import Sannav, SannavError

FIELDS = ["switchName", "slotNumber", "portNumber", "name", "type", "state",
          "status", "persistentDisable", "remotePortWwn"]

try:
    with Sannav() as api:
        ports = api.get_all("/inventory/switchports/", "switchPorts")
    if not ports or any("state" not in p for p in ports):
        raise SannavError("no ports, or no port state, in the reply")
except (SannavError, KeyError) as e:
    print(f"UNKNOWN: {e}", file=sys.stderr)
    sys.exit(3)

writer = csv.DictWriter(sys.stdout, FIELDS, extrasaction="ignore")
writer.writeheader()
writer.writerows(p for p in ports if str(p["state"]).lower() != "online")
print(f"Checked {len(ports)} ports", file=sys.stderr)
```

```python
#!/usr/bin/env python3
# sannav-zone-snapshot.py - create a zoning snapshot in SANnav for each fabric
# Needs SANnav 2.4.0+, Fabric OS 9.0.0+ on each seed switch, and unique fabric names.
# The snapshots stay IN SANnav. You also need SANnav and switch backups saved elsewhere.
# SANnav makes no new snapshot if the zoning hasn't changed. Read its reply for each fabric.
# This script never deletes anything.
# Exit codes: 0 = every request accepted, 1 = check the listed fabrics, 3 = UNKNOWN

import sys
from datetime import datetime

from sannav_api import Sannav, SannavError

problems = 0
try:
    with Sannav() as api:
        reply = api.call("GET", "/discovery/fabrics/")
        fabrics = reply.get("Fabrics") if isinstance(reply, dict) else None
        if not fabrics:
            raise SannavError("no fabrics returned")
        for fabric in fabrics:
            name = f"auto-{datetime.now():%Y%m%d-%H%M%S}"
            try:
                result = api.call("POST", "/zoning/snapshots",
                                  body={"fabricName": fabric["name"], "name": name})
                if str(result.get("code")) != "200":
                    raise SannavError(str(result))
                print(f"OK    {fabric['name']}: {result.get('message')}")
            except SannavError as e:
                print(f"CHECK {fabric['name']}: {e}", file=sys.stderr)
                problems += 1
except (SannavError, KeyError) as e:
    print(f"UNKNOWN: {e}", file=sys.stderr)
    sys.exit(3)

sys.exit(1 if problems else 0)
```

```python
#!/usr/bin/env python3
# sannav-firmware-check.py - check each switch against your minimum firmware
# Exit codes: 0 = all OK, 1 = update needed, 3 = UNKNOWN (some could not be checked)

import re
import sys

from sannav_api import Sannav, SannavError

# EXAMPLE ONLY: set your approved minimum for each switch name
BASELINE = {
    "dc1-san-sw01": "9.2.2a",
}


def parse(version):
    """9.2.1 < 9.2.1a < 9.2.1b < 9.2.2. Returns None if the format isn't known."""
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)([a-z]?)(\d*)", str(version).strip())
    if not m or (m[5] and not m[4]):
        return None
    return int(m[1]), int(m[2]), int(m[3]), m[4], int(m[5] or 0)


def main():
    if any(parse(v) is None for v in BASELINE.values()):
        print("UNKNOWN: a minimum version is not valid", file=sys.stderr)
        return 3
    try:
        with Sannav() as api:
            switches = api.get_all("/inventory/switches/", "switches")
    except (SannavError, KeyError) as e:
        print(f"UNKNOWN: {e}", file=sys.stderr)
        return 3

    old = unknown = 0
    seen = set()
    for sw in switches:
        name, version = sw.get("name"), sw.get("firmwareVersion")
        seen.add(name)
        current, minimum = parse(version), BASELINE.get(name)
        if minimum is None or current is None:
            print(f"UNKNOWN  {name}: version {version}, minimum {minimum}")
            unknown += 1
        elif current < parse(minimum):
            print(f"UPDATE   {name}: {version} (minimum {minimum})")
            old += 1
        else:
            print(f"OK       {name}: {version}")
    for name in sorted(set(BASELINE) - seen):
        print(f"UNKNOWN  {name}: not found in SANnav")
        unknown += 1

    print(f"Update needed: {old} | Unknown: {unknown} | Switches found: {len(switches)}")
    return 1 if old else 3 if unknown or not switches else 0


if __name__ == "__main__":
    sys.exit(main())
```


## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Sannav — Procedures](../procedures/)
- [Sannav — CLI Reference](../cli-reference/)
- [Sannav — Health Checks](../health-checks/)
