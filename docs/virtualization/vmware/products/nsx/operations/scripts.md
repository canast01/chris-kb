---
tags:
  - nsx
  - nsx-4
  - operations
  - vmware
description: "A read-only NSX health script in Python: manager cluster, nodes, alarms, BGP, certificates, backups and IP pools, with certificate checks on."
---
# NSX — Scripts

<div class="kb-summary">
One read-only script that checks the health of NSX. It keeps the certificate check on, asks for the password, and says UNKNOWN when it gets no clear answer.

*Applies to: NSX 9.x · NSX 4.2*
</div>

## Before you begin

- **Access:** an account with the *Auditor* role. Don't use `admin`
- **CA file:** the certificate of the CA that signed the NSX Manager's certificate, in PEM format. Get it from the team that runs your CA
- **Name:** use the full name that's in the certificate, not the IP address
- **Computer:** Python 3.9 or later. No extra packages are needed
- **Tested:** with a fake server that answers in the documented format, not with a real NSX. Try it in a lab first

---

## Run It

```bash
python3 nsx_health.py nsx.example.com --ca-file corp-ca.pem --user audit-user
echo "code: $?"
```

It asks for the password, so the password isn't saved in your command history.

| Result | Code | What to do |
|---|---|---|
| `OK` | 0 | These checks found nothing. Other faults are still possible |
| `PROBLEM` | 2 | Read the `PROBLEM` lines and start with the first one |
| `UNKNOWN` | 3, or any other code | A check got no clear answer. **Never read this as healthy** |

If the certificate check fails, **stop**. Don't switch the check off. Find out first why the certificate or the name is wrong.

## The Script

Save it as `nsx_health.py`:

```python
#!/usr/bin/env python3
"""Read-only NSX check for the Local Manager API of NSX 4.2 and 9.x.

It only sends GET requests. Result codes: 0 = OK, 2 = PROBLEM, 3 = UNKNOWN.
Treat any other code as UNKNOWN. Needs Python 3.9 or later, no extra packages.
"""
import argparse, base64, getpass, json, ssl, sys, time
import urllib.parse, urllib.request

DAY = 86400
problems, unknowns = [], []


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Never follow a redirect, so the password can't go to another server."""
    def redirect_request(self, *args, **kwargs):
        return None


class Nsx:
    def __init__(self, host, user, password, ca_file):
        # cafile switches on both checks: the signer and the name
        tls = urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=ca_file))
        self.opener = urllib.request.build_opener(tls, NoRedirect)
        self.base = f"https://{host}"
        token = base64.b64encode(f"{user}:{password}".encode()).decode()
        self.headers = {"Authorization": f"Basic {token}", "Accept": "application/json"}

    def get(self, path, **query):
        url = self.base + path + ("?" + urllib.parse.urlencode(query) if query else "")
        request = urllib.request.Request(url, headers=self.headers)
        with self.opener.open(request, timeout=30) as reply:
            return json.load(reply)

    def every(self, path, **query):
        """All results of a list, page by page."""
        items, cursor, seen = [], None, set()
        while True:
            page = self.get(path, **query, **({"cursor": cursor} if cursor else {}))
            items += page.get("results") or []
            if cursor is None and "results" not in page and page.get("result_count") != 0:
                raise ValueError(f"no list in the answer of {path}")
            cursor = page.get("cursor")
            if not cursor:
                return items
            if cursor in seen:
                raise ValueError(f"{path} repeats the same page")
            seen.add(cursor)


def cluster(nsx, args):
    status = nsx.get("/api/v1/cluster/status")["detailed_cluster_status"]
    groups = status["groups"]
    if not groups:
        raise ValueError("no cluster groups in the answer")
    print(f"Manager cluster: {status['overall_status']}, {len(groups)} groups")
    if status["overall_status"] != "STABLE":
        problems.append(f"manager cluster is {status['overall_status']}")
    for g in groups:
        if g["group_status"] != "STABLE":
            problems.append(f"cluster group {g['group_type']} is {g['group_status']}")


def nodes(nsx, args):
    for kind in ("HOST", "EDGE"):
        n = nsx.get("/api/v1/transport-nodes/status", node_type=kind)
        up, down, degraded, unknown = (n[k + "_count"] for k in ("up", "down", "degraded", "unknown"))
        print(f"{kind} nodes: {up} up, {down} down, {degraded} degraded, {unknown} unknown")
        if down or degraded:
            problems.append(f"{kind} nodes: {down} down, {degraded} degraded")
        if unknown:
            unknowns.append(f"{unknown} {kind} nodes have no known status")
        if not up + down + degraded + unknown:
            unknowns.append(f"no {kind} nodes were counted. Is that right for this NSX?")


def alarms(nsx, args):
    found = nsx.every("/api/v1/alarms", status="OPEN", severity="CRITICAL,HIGH")
    print(f"Open alarms, critical or high: {len(found)}")
    for a in found:
        problems.append(f"alarm {a['severity']}: {a['summary']} ({a.get('node_display_name', a['node_id'])})")


def bgp(nsx, args):
    count = 0
    for t0 in nsx.every("/policy/api/v1/infra/tier-0s"):
        for ls in nsx.every(f"/policy/api/v1{t0['path']}/locale-services"):
            for p in nsx.every(f"/policy/api/v1{ls['path']}/bgp/neighbors/status"):
                count += 1
                if p["connection_state"] != "ESTABLISHED":
                    problems.append(f"BGP {t0['display_name']} to {p['neighbor_address']} is {p['connection_state']}")
    print(f"BGP sessions read: {count}" + ("" if count else " (right only if you don't use BGP)"))


def certificates(nsx, args):
    found = nsx.every("/api/v1/trust-management/certificates", details="true")
    if not found:
        raise ValueError("no certificates in the answer")
    used = [c for c in found if c.get("used_by")]
    print(f"Certificates: {len(found)}, of which {len(used)} in use")
    if not used:
        unknowns.append("no certificate is marked as in use")
    for c in used:
        # not_after is in milliseconds. The chain is as good as its first certificate to end
        days = int((min(d["not_after"] for d in c["details"]) / 1000 - time.time()) // DAY)
        if days < args.cert_days:
            problems.append(f"certificate {c['display_name']} " + (f"ends in {days} days" if days >= 0 else "has expired"))


def backup(nsx, args):
    history = nsx.get("/api/v1/cluster/backups/history")
    for part in ("cluster", "node"):
        runs = [r for r in history.get(f"{part}_backup_statuses") or [] if r.get("end_time")]
        good = [r["end_time"] for r in runs if r["success"]]
        if not good:
            problems.append(f"no successful {part} backup in the history")
            continue
        hours = (time.time() - max(good) / 1000) / 3600
        print(f"Last good {part} backup: {hours:.0f} hours ago")
        if hours > args.backup_hours:
            problems.append(f"the last good {part} backup is {hours:.0f} hours old")
        if not max(runs, key=lambda r: r["end_time"])["success"]:
            problems.append(f"the newest {part} backup failed")


def ip_pools(nsx, args):
    for pool in nsx.every("/policy/api/v1/infra/ip-pools"):
        usage = pool.get("pool_usage") or {}
        total, free = usage.get("total_ips"), usage.get("available_ips")
        if not total or free is None:
            unknowns.append(f"IP pool {pool['display_name']} gave no numbers")
        elif 100 * (total - free) / total >= args.pool_percent:
            problems.append(f"IP pool {pool['display_name']}: {free} of {total} addresses left")


def main():
    p = argparse.ArgumentParser(description="Read-only NSX check")
    p.add_argument("manager", help="full name of the NSX Manager, as in its certificate")
    p.add_argument("--ca-file", required=True, help="PEM file of the CA that signed its certificate")
    p.add_argument("--user", required=True, help="an account with the Auditor role")
    p.add_argument("--cert-days", type=int, default=60)
    p.add_argument("--backup-hours", type=int, default=24)
    p.add_argument("--pool-percent", type=int, default=80)
    args = p.parse_args()

    try:
        nsx = Nsx(args.manager, args.user, getpass.getpass(f"Password for {args.user}: "), args.ca_file)
        nsx.get("/api/v1/cluster/status")   # one try only: a wrong password can lock the account
    except Exception as e:
        print(f"UNKNOWN: could not sign in: {e}")
        return 3
    for check in (cluster, nodes, alarms, bgp, certificates, backup, ip_pools):
        try:
            check(nsx, args)
        except Exception as e:   # a missing field or answer is never "OK"
            unknowns.append(f"{check.__name__}: {type(e).__name__}: {e}")

    for x in problems:
        print("PROBLEM:", x)
    for x in unknowns:
        print("UNKNOWN:", x)
    if problems:
        print("RESULT: PROBLEM" + (" (some checks are also UNKNOWN)" if unknowns else ""))
        return 2
    if unknowns:
        print("RESULT: UNKNOWN. Don't treat this as healthy")
        return 3
    print("RESULT: OK (these checks only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

## What It Checks

| Check | Problem when |
|---|---|
| Manager cluster | the cluster or one of its groups isn't `STABLE` |
| Host and Edge nodes | a node is down or degraded |
| Alarms | an open alarm is critical or high |
| BGP | a session of a Tier-0 gateway isn't `ESTABLISHED` |
| Certificates in use | one ends within 60 days |
| Backups | the last good one is over 24 hours old, or the newest one failed |
| IP pools | 80% or more of the addresses are used |

Change the limits with `--cert-days`, `--backup-hours` and `--pool-percent`. They're starting points, not limits from Broadcom.

**Not checked:** firewall rules, real traffic between VMs, NSX projects and Global Managers.

## Verify

- The numbers of host and Edge nodes are the ones you expect
- The number of BGP sessions is right. `0` is right only if you don't use BGP
- Stop a test node in a lab: the script must show `PROBLEM`

---

## See also

- [NSX — Health Checks](health-checks.md)
- [NSX — Procedures](procedures.md)
- [NSX — CLI Reference](cli-reference.md)
- [NSX API reference (Broadcom)](https://developer.broadcom.com/xapis/nsx-t-data-center-rest-api/latest/)
