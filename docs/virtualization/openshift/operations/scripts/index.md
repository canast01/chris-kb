---
tags:
  - operations
description: "A tested, read-only health check, with safe alternatives to unsafe OpenShift scripts."
---
# OpenShift — Scripts

<div class="kb-summary">
A tested, read-only health check, with safe alternatives to unsafe OpenShift scripts.

*Applies to: OpenShift Container Platform 4.22*
</div>

```d2
direction: down

read_only_checks: "Read-only checks" {shape: rectangle}
ok_problem_or_unknown: "OK, PROBLEM or UNKNOWN" {shape: rectangle}
a_person_reviews_it: "A person reviews it" {shape: rectangle}
approved_change: "Approved change" {shape: rectangle}
check_again: "Check again" {shape: rectangle}

read_only_checks -> ok_problem_or_unknown
ok_problem_or_unknown -> a_person_reviews_it
a_person_reviews_it -> approved_change
approved_change -> check_again
```

## Before you begin

- **Version:** these steps were checked against the **4.22** docs. OpenShift 5.0 is also
  available, so use the guide for your version
- **Access:** use your own account, with only the access you need
- **Cluster:** run `oc whoami --show-server` first, to check that you're on the right cluster
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow Red Hat's docs, but **weren't run on a real cluster**

---

!!! danger "Stop using the old scripts from this page"
    - **Health and drain scripts:** they could miss a degraded operator. Two of them could
      report success **even when `oc` failed**. Check any clusters that relied on them
    - **Certificate scripts:** they approved **every request without checking it**. Review
      what they approved. On bare metal and other UPI clusters,
      [put a safe method in place](../procedures/index.md#approve-certificate-requests) so
      valid requests don't get stuck
    - **etcd backup script:** it turned off SSH host key checks, and might have checked
      **an older snapshot**. Check your latest backup

## openshift_health.py

This checks the cluster version, operators, nodes, machine config pools, etcd members and
pending certificate requests. It **never changes the cluster**. It needs Python 3 and an
`oc` that's already signed in. It was tested on Python 3.9 and 3.14 with a fake `oc`, but
**not on a real cluster**. It doesn't support hosted control planes.

| Option | Meaning |
|---|---|
| `--expect-nodes` | How many nodes the cluster should have. Required |
| `--minor-update` | Also reports anything with `Upgradeable=False` |

It returns `0` (OK), `2` (PROBLEM) or `3` (UNKNOWN). If `oc` fails, data is missing or a
condition is `Unknown`, it **never returns `0`**. If it finds a problem too, it returns
`2`. An update or drain in progress also returns `2`. It doesn't check alerts, storage,
networking, apps or backups.

```python
#!/usr/bin/env python3
"""Read-only OpenShift 4 health check. It never changes the cluster.

Result codes: 0 = OK, 2 = PROBLEM, 3 = UNKNOWN (a check couldn't be completed).
Not for hosted control planes.
"""
import argparse
import json
import subprocess
import sys

problems, unknowns = [], []


class Parser(argparse.ArgumentParser):
    def error(self, message):
        print(f"UNKNOWN: {message}", file=sys.stderr)
        sys.exit(3)


def run(*args):
    """Run one read-only oc command. Return its output, or None if it fails."""
    try:
        r = subprocess.run(("oc",) + args, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=90)
    except (OSError, subprocess.TimeoutExpired) as e:
        unknowns.append(f"oc {' '.join(args)}: {type(e).__name__}")
        return None
    if r.returncode != 0:
        unknowns.append(f"oc {' '.join(args)}: failed with code {r.returncode}")
        return None
    return r.stdout.decode("utf-8", "replace")


def items(resource, allow_empty=False):
    """Return every object of one type. Bad or missing data is UNKNOWN."""
    text = run("get", resource, "-o", "json")
    if text is None:
        return []
    try:
        data = json.loads(text)
        found = data["items"]
        names = [x["metadata"]["name"] for x in found]
        if data.get("metadata", {}).get("continue") or not all(names):
            raise ValueError
    except (ValueError, KeyError, TypeError, AttributeError):
        unknowns.append(f"{resource}: the data is incomplete or isn't valid")
        return []
    if not found and not allow_empty:
        unknowns.append(f"{resource}: nothing was listed")
    return found


def check(kind, obj, wanted):
    """Compare conditions by name. A missing or Unknown condition is UNKNOWN."""
    name = f"{kind} {obj['metadata']['name']}"
    try:
        conds = {c["type"]: c["status"] for c in obj["status"]["conditions"]}
    except (KeyError, TypeError):
        unknowns.append(f"{name}: no conditions were reported")
        return
    for cond, good in wanted.items():
        value = conds.get(cond)
        if value not in ("True", "False"):
            unknowns.append(f"{name}: {cond} is {value or 'missing'}")
        elif value != good:
            problems.append(f"{name}: {cond}={value}")


def main():
    p = Parser(description="Read-only OpenShift 4 health check")
    p.add_argument("--expect-nodes", type=int, required=True,
                   help="how many nodes the cluster should have")
    p.add_argument("--minor-update", action="store_true",
                   help="also report operators that block a minor update")
    a = p.parse_args()
    if a.expect_nodes < 1:
        p.error("--expect-nodes must be 1 or more")

    server = run("whoami", "--show-server")
    print(f"Cluster: {(server or '').strip() or 'UNKNOWN'}")
    if server is not None and not server.strip():
        unknowns.append("oc whoami --show-server: no address was returned")

    versions = items("clusterversions.config.openshift.io")
    for v in versions:
        check("clusterversion", v, {"Available": "True", "Failing": "False",
                                    "Progressing": "False"})

    operators = items("clusteroperators.config.openshift.io")
    for o in operators:
        check("operator", o, {"Available": "True", "Degraded": "False",
                              "Progressing": "False"})
    if a.minor_update:
        for o in versions + operators:
            conds = (o.get("status") or {}).get("conditions") or []
            # Red Hat: a missing or Unknown Upgradeable condition doesn't block updates
            if any(c.get("type") == "Upgradeable" and c.get("status") == "False"
                   for c in conds):
                problems.append(f"{o['metadata']['name']}: blocks minor updates")

    nodes = items("nodes")
    for n in nodes:
        check("node", n, {"Ready": "True", "MemoryPressure": "False",
                          "DiskPressure": "False", "PIDPressure": "False"})
        if (n.get("spec") or {}).get("unschedulable"):
            problems.append(f"node {n['metadata']['name']}: scheduling is turned off")
    if nodes and len(nodes) != a.expect_nodes:
        problems.append(f"nodes: found {len(nodes)}, expected {a.expect_nodes}")

    pools = items("machineconfigpools.machineconfiguration.openshift.io")
    for m in pools:
        check("pool", m, {"Updated": "True", "Updating": "False",
                          "Degraded": "False"})
        if (m.get("spec") or {}).get("paused"):
            problems.append(f"pool {m['metadata']['name']}: paused")

    for e in items("etcds.operator.openshift.io"):
        check("etcd", e, {"EtcdMembersAvailable": "True"})

    csrs = items("certificatesigningrequests.certificates.k8s.io", allow_empty=True)
    for c in csrs:
        if not (c.get("status") or {}).get("conditions"):
            who = (c.get("spec") or {}).get("username", "unknown user")
            problems.append(f"CSR {c['metadata']['name']}: pending, from {who}. "
                            "Review it before you approve it")

    print(f"Read: {len(operators)} operators, {len(nodes)} nodes, "
          f"{len(pools)} pools, {len(csrs)} CSRs")
    for x in problems:
        print(f"PROBLEM: {x}")
    for x in unknowns:
        print(f"UNKNOWN: {x}")
    if problems:
        print("RESULT: PROBLEM" + (" (some checks are also UNKNOWN)" if unknowns else ""))
        return 2
    if unknowns:
        print("RESULT: UNKNOWN. Don't treat this as healthy")
        return 3
    print("RESULT: OK (these checks only)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:  # any surprise is UNKNOWN, never OK
        print(f"RESULT: UNKNOWN. The check stopped: {type(e).__name__}")
        sys.exit(3)
```

```bash
python3 openshift_health.py --expect-nodes 3
echo "Result: $?"
```

```text title="Example output (test data)"
Cluster: https://api.test.example.com:6443
Read: 2 operators, 3 nodes, 2 pools, 1 CSRs
PROBLEM: operator storage: Degraded=True
PROBLEM: CSR csr-1: pending, from system:node:w9. Review it before you approve it
RESULT: PROBLEM
Result: 2
```

## Safe alternatives

| Old script | Use instead |
|---|---|
| `cluster-health-check.sh`, `health-check.sh` | `openshift_health.py` |
| `auto-approve-csrs.sh`, `csr-approve.sh` | [Check each request](../procedures/index.md#approve-certificate-requests) |
| `etcd-backup.sh` | [etcd backup steps](../backup-restore/index.md#etcd-backup-procedure) |
| `node-drain.sh` | [Node maintenance](../procedures/index.md#node-maintenance-procedure). **Stop if anything fails** |
| `pod-restart-detector.sh` | The command below |

This lists pods with their restart counts, but doesn't restart anything:

```bash
oc get pods -A -o custom-columns='NAMESPACE:.metadata.namespace,POD:.metadata.name,RESTARTS:.status.containerStatuses[*].restartCount'
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/openshift_container_platform/4.22/html/cli_tools/openshift-cli-oc
```

A high number may be old. Check the pod's events and recent logs before you act.

## Verify

- The script on your computer matches the one on this page
- A test with a user who can't read nodes returns `3` (UNKNOWN), or `2` if it finds a
  problem too. It should **never return `0`**
- Your monitoring sends an alert for `2`, `3` and any other unexpected result
- No old approval or drain scripts are still scheduled

---

## See also

- [OpenShift — CLI Reference](../cli-reference/)
- [OpenShift — Procedures](../procedures/)
