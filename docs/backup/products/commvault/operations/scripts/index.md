---
tags:
  - commvault
  - operations
  - automation
description: "Three tested Python scripts for the Commvault REST API: check jobs and storage, find old backups, and export jobs as CSV."
---
# Commvault — Scripts

<div class="kb-summary">
Three scripts that check Commvault and change nothing in it.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
t: "Token file"
a: "cv_api.py"
c: "Command Center"
s1: "cv_check.py"
s2: "cv_old_backups.py"
s3: "cv_jobs_csv.py"
t -> a
a -> c: "HTTPS"
s1 -> a
s2 -> a
s3 -> a
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a Commvault user that can only view. Python 3.9 or later, on Linux or macOS
- **Changes:** the scripts only read, except that they **renew their own token** when it expires
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

**Tested** against a small stand-in server, in 30 cases: good and bad jobs, many pages, no rights, an expired token, two scripts at once, and no connection. The stand-in checks each path and field name against [Commvault's API pages](https://api.commvault.com/). **They never ran against a real Commvault.** Compare the first results with Command Center.

## Set Up

**1. A user** for the scripts, with view rights only.

**2. A token.** Sign in as this user: user name, **Profile > Access tokens > Add token**.

- Choose how long it can be renewed
- **Scope: Custom**, with only these: `/Jobs`, `/V4/mediaAgent`, `/StoragePool`, `/V4/TriggeredAlerts`, `/V4/AccessToken/Renew`
- Add the address of your script computer to the **IP allowlist**

You see both tokens **only once**. More: [Create an access token](https://documentation.commvault.com/11.44/software/creating_access_token.html).

**3. The token file.** This keeps the tokens out of your shell's history:

```bash
umask 077
mkdir -p ~/.config/commvault
nano ~/.config/commvault/token.json
```

```json
{"accessToken": "<access_token>", "refreshToken": "<refresh_token>"}
```

**4. The settings:**

```bash
export CV_URL=https://commandcenter.example.com
export CV_TOKEN_FILE=~/.config/commvault/token.json
```

With a CA of your own, add `export CV_CA=/path/to/ca.pem`. **Never turn off the certificate check.**

!!! warning "One token file for each computer"
    A token pair works only until it's renewed. If a **copy** of the old pair is used later, Commvault deletes all tokens of this chain. So don't copy the file. See [Renew tokens](https://documentation.commvault.com/11.44/software/using_refresh_tokens_to_renew_access_tokens.html).

## The Shared Part

Save it as `cv_api.py`. The other scripts must be in the same folder.

```python
"""cv_api.py: read lists from the Commvault REST API. Needs Python 3.9 or later, on Linux or macOS.

CV_URL         https://commandcenter.example.com
CV_TOKEN_FILE  JSON file: {"accessToken": "...", "refreshToken": "..."}. Only you may read it (chmod 600)
CV_CA          optional: file with the CA certificate, if your computer doesn't trust it yet

Access tokens expire soon. This file then renews the token, and saves the new pair in CV_TOKEN_FILE.
Give each computer its own token. An old pair that is used again makes Commvault delete all tokens of that chain.
"""
import fcntl, json, os, ssl, sys, tempfile, urllib.error, urllib.parse, urllib.request


def stop(text):
    print("UNKNOWN ", text)
    sys.exit(2)


def setting(name):
    return os.environ.get(name) or stop(f"set {name}")


class Commvault:
    def __init__(self):
        self.url = setting("CV_URL").rstrip("/")
        if not self.url.startswith(("https://", "http://127.0.0.1")):
            stop("CV_URL must start with https://")
        self.file = os.path.realpath(setting("CV_TOKEN_FILE"))
        try:
            self.tokens = self.load()
            self.tls = ssl.create_default_context(cafile=os.environ.get("CV_CA"))
        except (OSError, ValueError, KeyError, TypeError) as e:
            stop(f"token file or CA file: {e!r}")

    def load(self):
        with open(self.file) as f:
            t = json.load(f)
        return {"accessToken": t["accessToken"], "refreshToken": t["refreshToken"]}

    def send(self, path, body=None):
        head = {"Accept": "application/json", "Authorization": "Bearer " + self.tokens["accessToken"]}
        if body is not None:
            head["Content-Type"] = "application/json"
            body = json.dumps(body).encode()
        request = urllib.request.Request(f"{self.url}/commandcenter/api{path}", data=body, headers=head)
        with urllib.request.urlopen(request, timeout=60, context=self.tls) as r:
            return json.load(r)

    def renew(self):
        """Only one script at a time may renew, so wait for the lock first."""
        folder = os.path.dirname(self.file)
        with open(self.file + ".lock", "w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            saved = self.load()
            if saved != self.tokens:
                self.tokens = saved  # another script has just renewed it
                return
            # Open the new file first. If that fails, the old pair is still unused.
            with tempfile.NamedTemporaryFile("w", dir=folder, delete=False) as new:
                try:
                    a = self.send("/V4/AccessToken/Renew", self.tokens)
                    a = a.get("tokenInfo", a)
                    self.tokens = {"accessToken": a["accessToken"], "refreshToken": a["refreshToken"]}
                    json.dump(self.tokens, new)
                    new.flush()
                    os.fsync(new.fileno())
                except BaseException:
                    os.unlink(new.name)
                    raise
            os.replace(new.name, self.file)

    def get(self, path, **query):
        full = path + ("?" + urllib.parse.urlencode(query) if query else "")
        try:
            try:
                return self.send(full)
            except urllib.error.HTTPError as e:
                if e.code != 401:
                    raise
            try:
                self.renew()
            except (urllib.error.HTTPError, KeyError) as e:
                stop(f"the token can't be renewed ({e}). Make a new one in Command Center")
            return self.send(full)
        except urllib.error.HTTPError as e:
            stop(f"{path}: HTTP {e.code} {e.read(300).decode(errors='replace')}")
        except (OSError, ValueError) as e:
            stop(f"{path}: {e}")

    def history(self, hours, category):
        """Finished jobs. category: 1 = backup, 2 = restore, 3 = admin."""
        jobs = {}
        while True:
            answer = self.get("/Jobs/History", completedJobLookupTime=int(hours * 3600), jobCategory=category,
                              start=len(jobs), limit=200, sort="jobs.jobSummary.jobId:-1")
            page = {j["jobSummary"]["jobId"]: j["jobSummary"] for j in answer.get("jobs") or []}
            if not set(page) - set(jobs):
                return list(jobs.values())
            jobs.update(page)


def content(job):
    """Which data a job protects: names to show, and numbers to compare."""
    s = job.get("subclient") or {}
    names = [s.get("clientName") or job.get("destClientName"), s.get("appName"), s.get("backupsetName"), s.get("subclientName")]
    return (s.get("clientId"), s.get("applicationId"), s.get("backupsetId"), s.get("subclientId")), " / ".join(n for n in names if n)


def good(job):
    """True if restores are possible: Completed, also with warnings or errors."""
    return job["status"].lower().startswith("completed")
```

## Check Everything

It finds failed backups that didn't work later either, an old DR backup, MediaAgents that are offline, full storage, and critical alerts. Save it as `cv_check.py`:

```python
#!/usr/bin/env python3
"""cv_check.py: check backup jobs, the DR backup, MediaAgents, storage and critical alerts. It changes nothing in Commvault, except that it may renew its own token.

Usage: cv_check.py [--hours 24] [--full 80]
Exit codes: 0 = all OK, 1 = a problem was found, 2 = something could not be checked
"""
import argparse
from cv_api import Commvault, content, good, stop

args = argparse.ArgumentParser()
args.add_argument("--hours", type=float, default=24, help="how far to look back")
args.add_argument("--full", type=float, default=80, help="highest used space of a storage pool, in percent")
args = args.parse_args()
cv = Commvault()
problems = 0


def bad(text):
    global problems
    problems += 1
    print("PROBLEM ", text)


jobs = cv.history(args.hours, 1)
if not jobs:
    stop(f"no finished backup jobs in the last {args.hours:g} hours. Check the rights of this token, and the plans")
# A failed job that later worked is not a problem, so keep only the newest job for the same data.
newest = {}
for j in sorted(jobs, key=lambda j: j["jobId"]):
    newest[content(j)[0]] = j
for j in newest.values():
    if not good(j):
        bad(f"{j['status']}: job {j['jobId']}, {content(j)[1]}: {j.get('pendingReason') or 'no reason given'}")
    elif j["status"].lower() != "completed":
        print(f"NOTE     {j['status']}: job {j['jobId']}, {content(j)[1]}")
print(f"         {len(jobs)} finished backup jobs read")

if not any("dr backup" in j.get("jobType", "").lower() and j["status"].lower() == "completed" for j in cv.history(args.hours, 3)):
    bad(f"no complete DR backup of the CommServe in the last {args.hours:g} hours")

agents = cv.get("/V4/mediaAgent").get("mediaAgents") or stop("no MediaAgents found. Check the rights of this token")
for a in agents:
    if a["status"] == "OFFLINE":
        bad(f"MediaAgent {a['name']} is offline: {a.get('offlineReason') or 'no reason given'}")
    elif a["status"] != "ONLINE":
        print(f"NOTE     MediaAgent {a['name']}: {a['status']}")
print(f"         {len(agents)} MediaAgents read")

pools = cv.get("/StoragePool").get("storagePoolList") or stop("no storage pools found. Check the rights of this token")
for p in pools:
    name = p["storagePoolEntity"]["storagePoolName"]
    if p["status"].lower() != "online":
        bad(f"storage pool {name} is {p['status']}")
    size = p.get("totalCapacity") or 0
    if size > 0:  # cloud storage has no size
        used = 100 * (size - p["totalFreeSpace"]) / size
        if used > args.full:
            bad(f"storage pool {name}: {used:.0f}% used")
print(f"         {len(pools)} storage pools read")

for a in cv.get("/V4/TriggeredAlerts").get("alertsTriggered") or []:
    if a["severity"] == "CRITICAL" and not a.get("readStatus"):
        bad(f"unread critical alert: {a['info']} ({a.get('detectedCriterion')})")

print("OK" if not problems else f"{problems} problems")
raise SystemExit(1 if problems else 0)
```

```bash
python3 cv_check.py
python3 cv_check.py --hours 72 --full 85
```

## Find Old Backups

A backup that **doesn't run at all** never shows as failed. This script finds it. Save it as `cv_old_backups.py`:

```python
#!/usr/bin/env python3
"""cv_old_backups.py: list data whose newest good backup is too old. It changes nothing in Commvault, except that it may renew its own token.

Usage: cv_old_backups.py [--hours 26] [--days 14]
It looks at data with at least one finished backup job in the last --days days, good or bad.
Data without any job in that time is not in the list.
Exit codes: 0 = all have a new backup, 1 = some don't, 2 = could not check
"""
import argparse, time
from cv_api import Commvault, content, good, stop

args = argparse.ArgumentParser()
args.add_argument("--hours", type=float, default=26)
args.add_argument("--days", type=float, default=14)
args = args.parse_args()
newest, names = {}, {}
for j in Commvault().history(args.days * 24, 1):
    key, names[key] = content(j)
    newest[key] = max(newest.get(key, 0), j["jobEndTime"] if good(j) else 0)
if not newest:
    stop("no backup jobs found. Check the rights of this token")
old = 0
for key, end in sorted(newest.items(), key=lambda x: x[1]):
    if time.time() - end > args.hours * 3600:
        old += 1
        when = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(end)) if end else f"no good backup in {args.days:g} days"
        print(f"OLD      {names[key]}: {when}")
print(f"{len(newest)} backups checked, {old} without a good job in the last {args.hours:g} hours")
raise SystemExit(1 if old else 0)
```

**It can't see** servers that had no job at all in the last 14 days. Compare the list with your inventory each month.

## Export Jobs

For a spreadsheet, or a report. Save it as `cv_jobs_csv.py`:

```python
#!/usr/bin/env python3
"""cv_jobs_csv.py: write finished backup jobs as CSV. It changes nothing in Commvault, except that it may renew its own token.

Usage: cv_jobs_csv.py [--hours 24] [--failed] > jobs.csv
"""
import argparse, csv, sys, time
from cv_api import Commvault, content, good

args = argparse.ArgumentParser()
args.add_argument("--hours", type=float, default=24)
args.add_argument("--failed", action="store_true", help="only jobs that can't be restored")
args = args.parse_args()


def safe(value):
    """A spreadsheet runs text that starts with one of these signs, so put a quote before it."""
    text = str(value if value is not None else "")
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


out = csv.writer(sys.stdout)
out.writerow(["job", "status", "data", "level", "ended (UTC)", "size in bytes", "reason"])
for j in Commvault().history(args.hours, 1):
    if args.failed and good(j):
        continue
    end = time.strftime("%Y-%m-%d %H:%M", time.gmtime(j["jobEndTime"]))
    row = [j["jobId"], j["status"], content(j)[1], j.get("backupLevelName"), end, j.get("sizeOfApplication"), j.get("pendingReason")]
    out.writerow([safe(v) for v in row])
```

```bash
python3 cv_jobs_csv.py --hours 168 --failed > failed.csv
```

## Run It Each Day

With `cron`, at 07:00. The mail program of the server must work:

```text
MAILTO=backup-team@example.com
CV_URL=https://commandcenter.example.com
CV_TOKEN_FILE=/home/<user>/.config/commvault/token.json
0 7 * * * python3 /opt/scripts/cv_check.py
```

**No mail is not proof that all is well.** The script also sends a mail when all is good. If none comes, look why.

## If It Doesn't Work

| Message | What to do |
|---|---|
| `the token can't be renewed` | It's too old, or an old copy was used. Make a new token |
| `HTTP 403` | The scope or the rights of the user are too small |
| `certificate verify failed` | Set `CV_CA` to the file of your CA |
| `no finished backup jobs` | The user can't see the jobs, or nothing ran. Both need a look |

## See also

- [Health Checks](../health-checks/index.md)
- [Command Line](../cli-reference/index.md)
- [Access Control](../../security/access-control/index.md)
