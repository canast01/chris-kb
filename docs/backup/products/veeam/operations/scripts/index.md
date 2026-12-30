---
tags:
  - veeam
  - operations
description: "Tested Python scripts for the Veeam REST API: check jobs, space and proxies, find machines without a new backup, and export sessions to CSV."
---
# Veeam — Scripts

<div class="kb-summary">
Three tested scripts that only read. They need just the role Backup Viewer.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
a: "Application:\nBackup Viewer"
s: "Scripts"
v: "Backup server"
m: "Monitoring\nor mail"
a -> s: "ID, secret"
s -> v: "reads"
s -> m: "exit code"
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

**Tested** means: 19 tests against a stand-in server that checks every call against Veeam's API list. They cover good and bad answers, several pages, wrong passwords, and missing rights.

## Before you begin

- **Access:** version 13.2: an *application* with the role Backup Viewer. Older: a user with that role, marked as a service account
- **Changes:** nothing. The scripts only read
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values
- **Computer:** Python 3.9 or later on Linux, macOS or Windows. **Not** on the backup server

## Set Up

1. In the **web UI**: **Configuration > Users & Roles > Applications > Add**
2. Choose the role **Backup Viewer**, and copy the client ID
3. Choose how long the secret is valid, and copy it. **You see it only once**
4. On the computer for the scripts:

```bash
umask 077                                   # new files are only for you
cat > ~/.veeam-secret                       # paste the secret, press Enter, then Ctrl+D
export VBR_URL=https://vbr.example.com
export VBR_ID=<client_id>
export VBR_SECRET_FILE=~/.veeam-secret
```

| Server | Also set |
|---|---|
| 13.1 | `VBR_API=1.3-rev2`, `VBR_LOGIN=user`, `VBR_ID=<user>` |
| 12.3.1 or 12.3.2 | `VBR_API=1.2-rev1`, `VBR_LOGIN=user`, `VBR_ID=<user>`, and port `:9419` in the address |
| With its own certificate | `VBR_CA=<file with the CA certificate>` |

If the certificate isn't trusted, the scripts stop. That's on purpose: otherwise they'd send the secret to anyone.

Put all four files in one folder.

## veeam_api.py

The part that all scripts share. It signs in and reads lists, page by page.

```python
"""veeam_api.py: sign in to the Veeam REST API and read lists. Needs Python 3.9 or later.

VBR_URL          https://vbr.example.com (version 13) or https://vbr.example.com:9419 (version 12)
VBR_ID           client ID of an application (13.2), or a user name
VBR_SECRET_FILE  file with the secret or the password. Only you may read it (chmod 600)
VBR_LOGIN        "app" (default) or "user"
VBR_API          API revision: 1.3-rev3 (13.2, default), 1.3-rev2 (13.1), 1.2-rev1 (12.3.1 and later)
VBR_CA           optional: file with the CA certificate, if your computer doesn't trust it yet
"""
import base64, json, os, ssl, sys, urllib.error, urllib.parse, urllib.request


def stop(text):
    print("UNKNOWN ", text)
    sys.exit(2)


def setting(name, default=None):
    value = os.environ.get(name, default)
    if not value:
        stop(f"set {name}")
    return value


class Veeam:
    def __init__(self):
        self.url = setting("VBR_URL").rstrip("/")
        if not self.url.startswith(("https://", "http://127.0.0.1")):
            stop("VBR_URL must start with https://")
        self.revision = os.environ.get("VBR_API", "1.3-rev3")
        self.tls = ssl.create_default_context(cafile=os.environ.get("VBR_CA"))
        self.token = None
        user = setting("VBR_ID")
        try:
            with open(setting("VBR_SECRET_FILE")) as f:
                secret = f.read().strip()
        except OSError as e:
            stop(e)
        if os.environ.get("VBR_LOGIN", "app") == "app":
            basic = base64.b64encode(f"{user}:{secret}".encode()).decode()
            answer = self.call("/api/oauth2/token", {"grant_type": "client_credentials"}, f"Basic {basic}")
        else:
            answer = self.call("/api/oauth2/token", {"grant_type": "password", "username": user, "password": secret})
        self.token = answer["access_token"]

    def call(self, path, form=None, auth=None):
        head = {"x-api-version": self.revision, "Accept": "application/json"}
        if auth or self.token:
            head["Authorization"] = auth or f"Bearer {self.token}"
        data = urllib.parse.urlencode(form).encode() if form else None
        try:
            with urllib.request.urlopen(urllib.request.Request(self.url + path, data, head), timeout=60, context=self.tls) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            stop(f"{path.split('?')[0]}: HTTP {e.code} {e.read(300).decode(errors='replace')}")
        except (OSError, ValueError) as e:
            stop(f"{path.split('?')[0]}: {e}")

    def all(self, path, **filters):
        """Read every page of a list."""
        rows = []
        while True:
            query = urllib.parse.urlencode({**filters, "skip": len(rows), "limit": 200})
            page = self.call(f"{path}?{query}")
            rows += page["data"]
            if not page["data"] or len(rows) >= page["pagination"]["total"]:
                return rows
```

## veeam_check.py

Checks jobs, free space, proxies and damaged restore points.

```bash
python3 veeam_check.py --free 20
```

```text
PROBLEM  job ath-vm-sql-daily: Failed, last run 2026-12-29T01:00:00Z
NOTE     job is disabled: ath-vm-test-daily
         42 jobs read
PROBLEM  repository ath-hard-01: 11% free (2200 GB)
         5 repositories read
         4 proxies read
2 problems
```

| Exit code | Meaning |
|---|---|
| 0 | All OK |
| 1 | At least one problem |
| 2 | **Could not check.** Treat this like a problem |

```python
#!/usr/bin/env python3
"""veeam_check.py: check jobs, repositories, proxies and restore points. It only reads.

Usage: veeam_check.py [--free PERCENT]
Exit codes: 0 = all OK, 1 = a problem was found, 2 = something could not be checked
"""
import argparse
from veeam_api import Veeam, stop

args = argparse.ArgumentParser()
args.add_argument("--free", type=float, default=15, help="smallest free space, in percent")
args = args.parse_args()
v = Veeam()
problems = 0


def bad(text):
    global problems
    problems += 1
    print("PROBLEM ", text)


jobs = v.all("/api/v1/jobs/states")
if not jobs:
    stop("this account sees no jobs. Check its role")
for j in jobs:
    if j["status"] == "Disabled":
        print("NOTE     job is disabled:", j["name"])
    elif j["lastResult"] in ("Failed", "Warning"):
        bad(f"job {j['name']}: {j['lastResult']}, last run {j.get('lastRun', 'unknown')}")
    elif not j.get("lastRun"):
        print("NOTE     job never ran:", j["name"])
print(f"         {len(jobs)} jobs read")

repos = v.all("/api/v1/backupInfrastructure/repositories/states")
if not repos:
    stop("this account sees no repositories. Check its role")
for r in repos:
    if not r["isOnline"]:
        bad(f"repository {r['name']} is offline")
    elif r["capacityGB"] > 0 and 100 * r["freeGB"] / r["capacityGB"] < args.free:
        bad(f"repository {r['name']}: {100 * r['freeGB'] / r['capacityGB']:.0f}% free ({r['freeGB']:.0f} GB)")
    if r["isOutOfDate"]:
        bad(f"repository {r['name']}: components are out of date")
print(f"         {len(repos)} repositories read")

proxies = v.all("/api/v1/backupInfrastructure/proxies/states")
for p in proxies:
    if p["isDisabled"]:
        print("NOTE     proxy is disabled:", p["name"])
    elif not p["isOnline"]:
        bad(f"proxy {p['name']} is offline")
    if p["isOutOfDate"]:
        bad(f"proxy {p['name']}: components are out of date")
print(f"         {len(proxies)} proxies read")

if v.revision >= "1.3-rev3":
    for p in v.all("/api/v1/restorePoints", isCorruptedFilter="true"):
        bad(f"restore point is corrupted: {p['name']}, {p['creationTime']}")
else:
    print("NOTE     corrupted restore points: only checked with 1.3-rev3 (version 13.2)")

print("OK" if not problems else f"{problems} problems")
raise SystemExit(1 if problems else 0)
```

## veeam_old_backups.py

A job can be green although a machine isn't in it any more. This script looks at the **machines**: which ones have no good restore point from the last hours?

```bash
python3 veeam_old_backups.py --hours 26
```

It doesn't know machines that were **never** backed up. Compare the list with vCenter for that. Machines that you retired also show up, as long as their backups exist.

```python
#!/usr/bin/env python3
"""veeam_old_backups.py: list machines without a new restore point. It only reads.

Usage: veeam_old_backups.py [--hours 26]
It looks at machines that already have a backup. A machine that was never backed up is not in the list.
Exit codes: 0 = all have a new restore point, 1 = some don't, 2 = could not check
"""
import argparse
from datetime import datetime, timedelta, timezone
from veeam_api import Veeam, stop

args = argparse.ArgumentParser()
args.add_argument("--hours", type=float, default=26)
args = args.parse_args()
v = Veeam()
since = (datetime.now(timezone.utc) - timedelta(hours=args.hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
known = {(o["platformName"], o["name"]) for o in v.all("/api/v1/backupObjects")}
if not known:
    stop("this account sees no backups. Check its role")
points = v.all("/api/v1/restorePoints", createdAfterFilter=since)
fresh = {(p["platformName"], p["name"]) for p in points
         if not p.get("isCorrupted") and not p.get("isIncomplete")}
old = sorted(known - fresh)
for platform, name in old:
    print(f"OLD      {name} ({platform})")
print(f"{len(known)} machines, {len(old)} without a good restore point in the last {args.hours:g} hours")
raise SystemExit(1 if old else 0)
```

## veeam_sessions.py

Writes all runs to a CSV file, for a report or an audit.

```bash
python3 veeam_sessions.py --days 30 > sessions.csv
python3 veeam_sessions.py --days 7 --failed > failed.csv
```

```python
#!/usr/bin/env python3
"""veeam_sessions.py: write the sessions of the last days to a CSV file. It only reads.

Usage: veeam_sessions.py [--days 7] [--failed] > sessions.csv
"""
import argparse, csv, sys
from datetime import datetime, timedelta, timezone
from veeam_api import Veeam

args = argparse.ArgumentParser()
args.add_argument("--days", type=float, default=7)
args.add_argument("--failed", action="store_true", help="only sessions with an error")
args = args.parse_args()
v = Veeam()
filters = {"createdAfterFilter": (datetime.now(timezone.utc) - timedelta(days=args.days)).strftime("%Y-%m-%dT%H:%M:%SZ")}
if args.failed:
    filters["resultFilter"] = "Failed"
out = csv.writer(sys.stdout)
out.writerow(["name", "type", "start", "end", "state", "result", "message"])
for s in v.all("/api/v1/sessions", **filters):
    r = s.get("result") or {}
    row = [s["name"], s["sessionType"], s["creationTime"], s.get("endTime", ""), s["state"], r.get("result", ""), r.get("message", "")]
    # A leading = + - or @ would run as a formula in Excel
    out.writerow(["'" + c if str(c)[:1] in "=+-@" and c else c for c in row])
```

## Run Every Morning

```bash
# crontab -e   (one line; the variables come from a file that only you can read)
30 7 * * * . $HOME/.veeam-env; cd $HOME/veeam && python3 veeam_check.py > check.log 2>&1 || mail -s "Veeam check" backup-team@example.com < check.log
```

In `~/.veeam-env`, write the `export` lines from above.

**Write down when the secret ends.** From that day, the scripts can't sign in, and end with exit code 2.

## See also

- [Morning Health Check](../morning-health-check/index.md)
- [CLI Reference](../cli-reference/index.md)
