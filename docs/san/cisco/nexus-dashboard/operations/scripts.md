---
tags:
  - san
  - operations
description: "A tested read-only Python script that checks Nexus Dashboard fabrics and open anomalies, and how to use an API key safely."
---
# Cisco Nexus Dashboard — Scripts

<div class="kb-summary">
One tested script that checks your fabrics, and how to use the API safely.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: right
c: "Scheduled\njob"
s: "nd_check.py"
n: "Nexus\nDashboard"
a: "Alert"
c -> s
s <-> n: "reads only"
s -> a: "exit code\n1 or 2"
```

!!! note "What was checked"
    The script was **tested in 22 cases with a small stand-in server**, built from Cisco's API pages. **It was never run on a real cluster.** Try it on a test system first.
## Before you begin

- **Access:** a local account with the role **Observer**, and an API key
- **Changes:** the script only reads
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

!!! danger "Stop using the old scripts from this page"
    - The old **zoning export** could save an error message, and then **delete your good exports**. Turn it off if it's scheduled
    - The old **problem report** said **0 problems** when it couldn't read anything
    - The old **firmware check** compared versions as text, and got the order wrong

## The API Key

- Only **local** accounts can have one. Make a separate account for the script, such as `svc-nd-check`
- Each account makes its own keys, so sign in as that account
- **Anyone with the key can do what the account can do.** Save it in a file that only the script's user can read:

```bash
umask 077
mkdir -p ~/.nd
read -rs KEY && printf '%s' "$KEY" > ~/.nd/key; unset KEY
```

Paste the key, and press Enter. It isn't shown, and it isn't saved in the history of the shell.

!!! warning "Don't copy `--insecure` from the examples"
    Cisco's example uses `curl --insecure`. It turns off the certificate check, so someone in between could steal your key.

## Check the Fabrics

It shows the level of each fabric, and counts the problems that nobody has acknowledged. Save it as `nd_check.py`:

```python
#!/usr/bin/env python3
"""Show the state of each fabric, and the open anomalies, in Nexus Dashboard. It only reads.

Set: ND_HOST, ND_USER, and ND_KEY_FILE (a file that holds only the API key).
Optional: ND_CA (the CA certificate file that signed the Nexus Dashboard certificate).
Exit code: 0 = nothing critical or major is open, 1 = something is, 2 = the check failed.
"""
import json, os, ssl, sys, urllib.error, urllib.parse, urllib.request

LEVELS = ("critical", "major", "minor", "warning")
PAGE = 100


def fail(text):
    print("CHECK FAILED:", text, file=sys.stderr)
    sys.exit(2)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Never follow a redirect: it would send the API key to another address."""
    def redirect_request(self, *args):
        return None


def get(path, **query):
    url = f"https://{HOST}/api/v1{path}"
    if query:
        url += "?" + urllib.parse.urlencode(query)
    request = urllib.request.Request(url, headers={
        "X-Nd-Username": USER, "X-Nd-Apikey": KEY, "Accept": "application/json"})
    try:
        with OPENER.open(request, timeout=30) as answer:
            data = json.load(answer)
    except urllib.error.HTTPError as error:
        fail(f"{path}: HTTP {error.code}")
    except (OSError, ValueError) as error:
        fail(f"{path}: {error}")
    if not isinstance(data, dict):
        fail(f"{path}: unexpected answer")
    return data


def rows(data, field, path):
    # A missing field is an error. It must never look like "no problems".
    if not isinstance(data.get(field), list):
        fail(f"{path}: no '{field}' list in the answer")
    return data[field]


def anomalies():
    path, seen, offset = "/analyze/anomalies/details", {}, 0
    while True:
        page = rows(get(path, max=PAGE, offset=offset), "anomalies", path)
        if not page:
            return list(seen.values())
        before = len(seen)
        for item in page:
            seen[json.dumps(item, sort_keys=True)] = item
        if len(seen) == before:
            fail(f"{path}: the same page came back twice")
        offset += len(page)


try:
    HOST, USER = os.environ["ND_HOST"], os.environ["ND_USER"]
    with open(os.environ["ND_KEY_FILE"]) as file:
        KEY = file.read().strip()
except KeyError as error:
    fail(f"set {error.args[0]}")
except OSError as error:
    fail(str(error))
if not KEY:
    fail("the key file is empty")
try:
    CONTEXT = ssl.create_default_context(cafile=os.environ.get("ND_CA") or None)
except OSError as error:
    fail(f"ND_CA: {error}")
OPENER = urllib.request.build_opener(
    NoRedirect, urllib.request.HTTPSHandler(context=CONTEXT))

fabrics = rows(get("/manage/fabricsSummary"), "fabrics", "/manage/fabricsSummary")
if not fabrics:
    fail("no fabrics. Check the rights of this user")
print("FABRICS")
bad = False
for fabric in fabrics:
    level = fabric.get("anomalyLevel")
    if not level:
        fail(f"no level for fabric {fabric.get('name', '?')}")
    bad = bad or level in ("critical", "major")
    print(f"  {fabric.get('name', '?')}: {level}")

count = dict.fromkeys(LEVELS, 0)
lines = []
for item in anomalies():
    level = item.get("severity")
    if level not in LEVELS:
        fail(f"unknown severity: {level}")
    if item.get("cleared") or item.get("acknowledged"):
        continue
    count[level] += 1
    if level in ("critical", "major"):
        lines.append(f"  {level}: {item.get('fabricName', '?')}: {item.get('title', '?')}")
print("OPEN ANOMALIES:", ", ".join(f"{n} {k}" for k, n in count.items()))
print("\n".join(sorted(lines)[:50]))
if len(lines) > 50:
    print(f"  ... and {len(lines) - 50} more")
sys.exit(1 if bad or lines else 0)
```

Run it:

```bash
export ND_HOST=nd.example.com
export ND_USER=svc-nd-check
export ND_KEY_FILE=~/.nd/key
export ND_CA=/etc/ssl/certs/company-ca.pem
python3 nd_check.py; echo "exit code $?"
```

`ND_CA` is the file with your company's CA certificate. Leave it out if the computer already trusts that CA.

```text title="Example output"
FABRICS
  dc1-fabric-a: healthy
  dc1-fabric-b: major
OPEN ANOMALIES: 0 critical, 1 major, 4 minor, 0 warning
  major: dc1-fabric-b: Switch can't be reached
exit code 1
```

| Exit code | Meaning |
|---|---|
| 0 | No critical or major problems |
| 1 | There's at least one |
| **2** | **The check itself failed.** Treat it as a problem, not as good news |

**`HTTP 401`** means that the name or key is wrong. **`HTTP 403`** means that this role isn't allowed to read that address. Ask for the smallest role that works.

!!! note "SAN fabrics"
    We couldn't confirm that these addresses return SAN fabrics as well. **Compare the list with Manage > Fabrics.** If one is missing, the script doesn't check it.

## Write Your Own

- Look at the API on your own cluster: `https://nd.example.com/help-center/swagger/`
- Start with [Cisco's introduction](https://developer.cisco.com/docs/nexus-dashboard/latest/getting-started/) and [how to sign in](https://developer.cisco.com/docs/nexus-dashboard/latest/authentication/)
- Treat a missing field as an **error**, never as zero
- Old addresses that contain `appcenter/cisco/ndfc` are marked *Legacy*. Don't build new scripts on them

## See also

- [Health Checks](health-checks.md)
- [Access Control](../security/access-control.md)
- [Alerts](alerts.md)
