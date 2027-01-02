---
tags:
  - netapp
  - ontap
  - operations
description: "Two small read-only check scripts for ONTAP: one with SSH, and one in Python with the REST API, that also notice when the check itself fails."
---
# ONTAP — Scripts

<div class="kb-summary">
Two small scripts that only read. Both also tell you when the check itself failed.

*Applies to: ONTAP 9.7 and later*
</div>

**The idea:** ask ONTAP only for what's wrong. And if there's no answer, say so. A check that shows green when it couldn't sign in is worse than none.

!!! note "What was checked"
    Both scripts were tested with a **fake** cluster: healthy, with faults, without rights, and with a wrong certificate. They weren't run on a real one. Try them on a test system first.

## Before you begin

Create a user that can **only read**, and give it a key for SSH:

```bash
security login create -user-or-group-name monitor -application http -authentication-method password -role readonly
security login create -user-or-group-name monitor -application ssh -authentication-method publickey -role readonly
security login publickey create -username monitor -index 0 -publickey "ssh-ed25519 AAAA... monitor@adminhost"
```

- **Never use `admin`** in a script
- **Never write a password** into a script, or type it as part of a command. Others can see it there
- **Never switch off the certificate or host key check.** Otherwise the script may send the password to a stranger

## Quick Check with SSH

Runs on Linux, macOS or WSL. Sign in once by hand first, and compare the host key.

```bash title="ontap_quick.sh"
#!/bin/bash
# Read-only. Each command should find nothing. Usage: ./ontap_quick.sh monitor@cluster1
set -u
target=${1:?Usage: $0 user@cluster}
bad=0
while IFS= read -r cmd; do
  if ! out=$(ssh -n -o BatchMode=yes "$target" "$cmd" 2>&1); then
    echo "CHECK FAILED: $cmd"; echo "$out"; exit 2
  fi
  if [[ $out == *"There are no entries matching your query"* ]]; then
    echo "OK    $cmd"
  else
    echo "LOOK  $cmd"; echo "$out"; bad=1
  fi
done <<'LIST'
cluster show -health false
storage aggregate show -state !online
volume show -state !online
storage disk show -broken
network interface show -status-oper down
snapmirror show -healthy false
LIST
exit $bad
```

```bash
chmod +x ontap_quick.sh
./ontap_quick.sh monitor@cluster1.example.com
```

## Full Check with Python

Needs Python 3.9 or later, and nothing else. It also runs on Windows.

```python title="ontap_check.py"
#!/usr/bin/env python3
"""Read-only check of an ONTAP cluster through its REST API.

Exit code: 0 = nothing found, 1 = look at the lines, 2 = the check itself failed.
"""
import base64
import getpass
import json
import os
import ssl
import sys
import urllib.request

FULL = 85  # percent


def read(host, login, tls, path):
    """Return all records, over as many answers as ONTAP needs."""
    rows = []
    while path:
        request = urllib.request.Request(
            f"https://{host}{path}",
            headers={"Authorization": "Basic " + login, "Accept": "application/json"},
        )
        with urllib.request.urlopen(request, context=tls, timeout=60) as answer:
            page = json.load(answer)
        rows += page["records"]
        path = page.get("_links", {}).get("next", {}).get("href")
    return rows


def check(get):
    """Return the list of findings."""
    found = []

    nodes = get("/api/cluster/nodes?fields=state")
    tiers = get("/api/storage/aggregates?fields=state,space.block_storage.used_percent")
    if not nodes or not tiers:
        raise RuntimeError("no nodes or no local tiers in the answer. Check the rights of the user")
    for n in nodes:
        if n.get("state") != "up":
            found.append(f"node {n['name']}: {n.get('state', 'no state')}")
    for t in tiers:
        used = t.get("space", {}).get("block_storage", {}).get("used_percent")
        if t.get("state") != "online":
            found.append(f"local tier {t['name']}: {t.get('state', 'no state')}")
        elif used is None:
            found.append(f"local tier {t['name']}: used space unknown")
        elif used >= FULL:
            found.append(f"local tier {t['name']}: {used}% used")

    for v in get("/api/storage/volumes?fields=state,svm.name,space.percent_used"):
        name = f"{v.get('svm', {}).get('name', '?')}:{v['name']}"
        used = v.get("space", {}).get("percent_used")
        if v.get("state") != "online":
            found.append(f"volume {name}: {v.get('state', 'no state')}")
        elif used is not None and used >= FULL:
            found.append(f"volume {name}: {used}% used")

    for d in get("/api/storage/disks?fields=state,container_type"):
        if "broken" in (d.get("state"), d.get("container_type")):
            found.append(f"disk {d['name']}: broken")

    for i in get("/api/network/ip/interfaces?fields=enabled,state,location.is_home"):
        if i.get("enabled") and i.get("state") != "up":
            found.append(f"address {i['name']}: {i.get('state', 'no state')}")
        elif i.get("location", {}).get("is_home") is False:
            found.append(f"address {i['name']}: not on its home port")

    for r in get("/api/snapmirror/relationships?fields=healthy,lag_time,destination.path"):
        name = r.get("destination", {}).get("path", "?")
        if r.get("healthy") is not True:
            found.append(f"SnapMirror {name}: not healthy")
        else:
            print(f"SnapMirror {name}: lag {r.get('lag_time', 'unknown')}")
    return found


def main():
    try:
        host = os.environ["ONTAP_HOST"]
        user = os.environ["ONTAP_USER"]
        password = os.environ.get("ONTAP_PASSWORD") or getpass.getpass()
        login = base64.b64encode(f"{user}:{password}".encode()).decode()
        tls = ssl.create_default_context(cafile=os.environ.get("ONTAP_CA"))
        found = check(lambda path: read(host, login, tls, path))
    except Exception as error:  # any problem means: we don't know
        print(f"CHECK FAILED: {type(error).__name__}: {error}")
        return 2
    print("\n".join(found) if found else "Nothing found.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
```

```bash
export ONTAP_HOST=cluster1.example.com ONTAP_USER=monitor
export ONTAP_CA=/etc/ssl/certs/company-ca.pem
python3 ontap_check.py
```

- It asks for the password. For a scheduled job, let your **password store** set `ONTAP_PASSWORD`
- `ONTAP_CA` is the file with your company's certificate authority. Leave it out if the computer trusts it already
- `CERTIFICATE_VERIFY_FAILED` means that the cluster has its own, unknown certificate. [Install a proper one](../security/encryption.md#change-the-web-certificate)

## Run It Every Morning

Both give back a number that monitoring tools understand:

| Number | Means |
|---|---|
| 0 | Nothing found |
| 1 | Look at the lines |
| 2 | **The check failed.** You don't know if the cluster is healthy |

**Treat 2 like an alarm.** For more than a few clusters, use [Unified Manager](https://docs.netapp.com/us-en/active-iq-unified-manager/) or [Harvest](https://netapp.github.io/harvest/) instead. For changes with Ansible, there's NetApp's collection [netapp.ontap](https://docs.ansible.com/ansible/latest/collections/netapp/ontap/index.html).

## See also

- [Health Checks](health-checks.md)
- [CLI Reference](cli-reference.md)
- [Access Control](../security/access-control.md)
