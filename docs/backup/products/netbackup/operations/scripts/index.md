---
tags:
  - netbackup
  - operations
description: "Tested Python scripts for the NetBackup REST API: check jobs, catalog backup and disk pools, find old backups, and export jobs to CSV."
---
# NetBackup — Scripts

<div class="kb-summary">
Three small scripts that only read. They need nothing but Python.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
k: "API key\nin a file"
s: "Script"
n: "Primary server\nREST API"
o: "OK or PROBLEM"
k -> s
s -> n: "reads"
s -> o
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** an API key of a user with a role that may only **view** jobs, images and storage
- **Changes:** the scripts only read
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

## Set Up

1. Make a user for the script. Give it a [role](../../security/access-control/index.md) that can only view
2. Sign in as this user. Profile icon, **Add API key**. Choose an end date. **You see the key only once.** An administrator can also do it: **Security > Access keys > API keys > Add**
3. Save the key in a file that only you can read:

```bash
umask 077
read -rs KEY && printf '%s' "$KEY" > ~/.nbu-key && unset KEY
export NBU_URL=https://primary.example.com NBU_KEY_FILE=~/.nbu-key
```

**Tested** with 22 checks against a stand-in server that follows the published API files of version 11.3. They were not run on a real primary server.

For an older release, set `NBU_API` to its [API version](https://sort.veritas.com/public/documents/nbu/11.3/windowsandunix/productguides/html/getting-started/). If your computer doesn't trust the server's certificate, set `NBU_CA` to a file with the CA certificate.

## The Shared Part

Save this as `nbu_api.py`. The other scripts need it in the same folder.

```python title="nbu_api.py"
"""nbu_api.py: read lists from the NetBackup REST API. Needs Python 3.9 or later.

NBU_URL       https://primary.example.com
NBU_KEY_FILE  file with an API key. Only you may read it (chmod 600)
NBU_API       API version: 14.0 (NetBackup 11.3, default). Older releases need a lower number
NBU_CA        optional: file with the CA certificate, if your computer doesn't trust it yet
"""
import json, os, ssl, sys, urllib.error, urllib.parse, urllib.request


def stop(text):
    print("UNKNOWN ", text)
    sys.exit(2)


def setting(name):
    return os.environ.get(name) or stop(f"set {name}")


class NetBackup:
    def __init__(self):
        self.url = setting("NBU_URL").rstrip("/")
        if not self.url.startswith(("https://", "http://127.0.0.1")):
            stop("NBU_URL must start with https://")
        try:
            with open(setting("NBU_KEY_FILE")) as f:
                key = f.read().strip()
            self.tls = ssl.create_default_context(cafile=os.environ.get("NBU_CA"))
        except OSError as e:
            stop(e)
        version = os.environ.get("NBU_API", "14.0")
        self.head = {"Authorization": key, "Accept": f"application/vnd.netbackup+json;version={version}"}

    def call(self, path, query):
        url = f"{self.url}/netbackup{path}?{urllib.parse.urlencode(query, quote_via=urllib.parse.quote)}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=self.head), timeout=60, context=self.tls) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            stop(f"{path}: HTTP {e.code} {e.read(300).decode(errors='replace')}")
        except (OSError, ValueError) as e:
            stop(f"{path}: {e}")

    def all(self, path, **query):
        """Read every page of a list. Jobs use a cursor, the other lists use an offset."""
        rows, place = [], {}
        while True:
            answer = self.call(path, {**query, "page[limit]": 100, **place})
            page = answer.get("data", [])
            rows += [r["attributes"] for r in page]
            pages = answer.get("meta", {}).get("pagination", {})
            following = pages.get("next")
            if not page or following is None:
                return rows
            if "offset" in pages:
                if following <= pages["offset"]:
                    return rows
                place = {"page[offset]": following}
            else:
                place = {"page[after]": following}
```

## Check Everything

It reports failed jobs, a missing catalog backup, and disk pools that are down or too full. If a job failed and a later one worked, that's no problem.

```python title="nbu_check.py"
#!/usr/bin/env python3
"""nbu_check.py: check backup jobs, the catalog backup and disk pools. It only reads.

Usage: nbu_check.py [--hours 24] [--full 80]
Exit codes: 0 = all OK, 1 = a problem was found, 2 = something could not be checked
"""
import argparse
from datetime import datetime, timedelta, timezone
from nbu_api import NetBackup, stop

args = argparse.ArgumentParser()
args.add_argument("--hours", type=float, default=24, help="how far to look back")
args.add_argument("--full", type=float, default=80, help="highest used space of a disk pool, in percent")
args = args.parse_args()
nbu = NetBackup()
problems = 0


def bad(text):
    global problems
    problems += 1
    print("PROBLEM ", text)


since = (datetime.now(timezone.utc) - timedelta(hours=args.hours)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
jobs = [j for j in nbu.all("/admin/jobs", filter=f"endTime ge {since}") if j["state"] == "DONE"]
if not jobs:
    stop(f"no finished jobs in the last {args.hours:g} hours. Check the role of this API key, and the policies")

# A failed job that later worked is not a problem, so keep only the newest job of each kind.
newest = {}
for j in sorted(jobs, key=lambda j: j["jobId"]):
    if j["jobType"] in ("BACKUP", "SNAPSHOT", "DUPLICATE", "REPLICATE", "DBBACKUP"):
        newest[j["jobType"], j.get("policyName"), j.get("clientName"), j.get("scheduleName")] = j
for (kind, policy, client, schedule), j in newest.items():
    if j["status"] == 1:
        print(f"NOTE     partly successful: job {j['jobId']}, {kind}, policy {policy}, client {client}")
    elif j["status"] != 0:
        bad(f"status {j['status']}: job {j['jobId']}, {kind}, policy {policy}, client {client}, schedule {schedule}")
print(f"         {len(jobs)} finished jobs read")

if not any(j.get("policyType") == "NBU_CATALOG" and j["status"] == 0 for j in jobs):
    bad(f"no successful catalog backup in the last {args.hours:g} hours")

pools = nbu.all("/storage/disk-pools")
for p in pools:
    if p["diskPoolState"] != "UP":
        bad(f"disk pool {p['name']} is {p['diskPoolState']}")
    size = p.get("usableSizeBytes") or 0
    if size > 0:
        used = 100 * (size - p["availableSpaceBytes"]) / size
        if used > args.full:
            bad(f"disk pool {p['name']}: {used:.0f}% used")
print(f"         {len(pools)} disk pools read")

print("OK" if not problems else f"{problems} problems")
raise SystemExit(1 if problems else 0)
```

```bash
python3 nbu_check.py --hours 24 --full 80
```

```text title="Example"
PROBLEM  status 58: job 4711, BACKUP, policy lnx_files_30d, client web1.example.com, schedule daily
NOTE     partly successful: job 4712, BACKUP, policy win_files_30d, client nas1.example.com
         250 finished jobs read
         2 disk pools read
1 problems
```

## Find Old Backups

```python title="nbu_old_backups.py"
#!/usr/bin/env python3
"""nbu_old_backups.py: list clients whose newest backup is too old. It only reads.

Usage: nbu_old_backups.py [--hours 26] [--days 14]
It looks at clients with at least one backup in the last --days days.
A client that was never backed up, or not in that time, is not in the list.
Exit codes: 0 = all have a new backup, 1 = some don't, 2 = could not check
"""
import argparse
from datetime import datetime, timedelta, timezone
from nbu_api import NetBackup, stop

args = argparse.ArgumentParser()
args.add_argument("--hours", type=float, default=26)
args.add_argument("--days", type=float, default=14)
args = args.parse_args()
now = datetime.now(timezone.utc)
first = (now - timedelta(days=args.days)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
newest = {}
for i in NetBackup().all("/catalog/images", filter=f"backupTime ge {first}"):
    made = datetime.fromisoformat(i["backupTime"].replace("Z", "+00:00"))
    key = (i["clientName"], i["policyName"])
    newest[key] = max(made, newest.get(key, made))
if not newest:
    stop("no backup images found. Check the role of this API key")
old = 0
for (client, policy), made in sorted(newest.items(), key=lambda x: x[1]):
    if now - made > timedelta(hours=args.hours):
        old += 1
        print(f"OLD      {client}, policy {policy}: {made:%Y-%m-%d %H:%M} UTC")
print(f"{len(newest)} clients and policies, {old} without a backup in the last {args.hours:g} hours")
raise SystemExit(1 if old else 0)
```

```text title="Example"
OLD      db3.example.com, policy lnx_files_30d: 2026-12-26 22:04 UTC
231 clients and policies, 1 without a backup in the last 26 hours
```

**It can't know about a server that was never in NetBackup.** Compare the list with your own list of servers. For weekly policies, use `--hours 170`.

## Export Jobs

```python title="nbu_jobs_csv.py"
#!/usr/bin/env python3
"""nbu_jobs_csv.py: write finished jobs as CSV, for a report or a support case. It only reads.

Usage: nbu_jobs_csv.py [--hours 24] [--failed] > jobs.csv
"""
import argparse, csv, sys
from datetime import datetime, timedelta, timezone
from nbu_api import NetBackup

args = argparse.ArgumentParser()
args.add_argument("--hours", type=float, default=24)
args.add_argument("--failed", action="store_true", help="only jobs with a status above 1")
args = args.parse_args()
since = (datetime.now(timezone.utc) - timedelta(hours=args.hours)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
query = f"endTime ge {since}" + (" and status gt 1" if args.failed else "")
names = ["jobId", "jobType", "status", "policyName", "policyType", "scheduleName", "clientName",
         "startTime", "endTime", "kilobytesTransferred"]
out = csv.writer(sys.stdout)
out.writerow(names)
for j in NetBackup().all("/admin/jobs", filter=query):
    row = [j.get(n) for n in names]
    # A leading quote stops a spreadsheet from reading a name as a formula.
    out.writerow(["'" + v if isinstance(v, str) and v[:1] in "=+-@" else v for v in row])
```

```bash
python3 nbu_jobs_csv.py --hours 168 --failed > failed-jobs.csv
```

## Run It Each Morning

```text title="crontab"
30 6 * * * cd /opt/nbu-scripts && NBU_URL=https://primary.example.com NBU_KEY_FILE=/opt/nbu-scripts/key python3 nbu_check.py || mail -s "NetBackup check" backup-team@example.com < /dev/null
```

This sends an empty mail when something is wrong. **Your monitoring should also notice when the script itself stops running.**

| Exit code | Meaning |
|---|---|
| 0 | All good |
| 1 | A problem was found |
| 2 | The script couldn't check. Treat it as a problem |

NetBackup deletes old jobs from its list after some days. For long reports, export regularly.

## See also

- [Health Checks](../health-checks/index.md)
- [CLI Reference](../cli-reference/index.md)
- [Access Control](../../security/access-control/index.md)
