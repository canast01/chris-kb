---
tags:
  - nutanix
  - operations
  - scripts
  - automation
description: "Small Nutanix scripts: a daily health report, waiting for the cluster to become healthy after maintenance, and listing VMs through the v4 API."
---
# Nutanix — Scripts

<div class="kb-summary">
Three small scripts that only read. None of them changes the cluster.

*Applies to: AOS 7.x · Prism Central pc.7.x*
</div>

---

## Before you begin

- Run the first two on a CVM as `nutanix`. Keep the originals somewhere else, such as Git, because upgrades can clean up a CVM.
- Don't add your own scheduled jobs to a CVM. Start scripts from a management server over SSH.
- Don't write passwords in a script.
- Try each script on a test cluster first.

```d2
direction: right

m: "Management server"
c: "CVM"
p: "Prism Central"
r: "Report"

m -> c: "SSH: health scripts"
m -> p: "9440: v4 API"
c -> r
p -> r
```

---

## Daily health report

```bash
#!/usr/bin/env bash
# health-report.sh - read-only overview of a Nutanix cluster
source /etc/profile

echo "== $(date) =="
ncli cluster info | grep -E "Cluster Name|Cluster Version"

echo; echo "== Services that aren't UP (only CVM lines = good) =="
cluster status 2>/dev/null | grep -v UP

for type in node disk; do
  echo; echo "== Failures the cluster can take: $type =="
  ncli cluster get-domain-fault-tolerance-status type=$type |
    grep -E "Component Type|Current Fault Tolerance"
done

echo; echo "== Storage pools =="
ncli storagepool list

echo; echo "== Open alerts =="
ncli alerts list max-alerts=20
```

Run it from your management server and keep the result there:

```bash
ssh nutanix@<cvm-ip> 'bash -s' < health-report.sh > "nutanix-$(date +%F).txt"
```

---

## Wait until the cluster is healthy

Use this between two nodes during maintenance. It ends when every component can take at least one node failure.

```bash
#!/usr/bin/env bash
# wait-healthy.sh - wait until the cluster can lose a node again
source /etc/profile
tries=${1:-120}          # 120 tries x 60 seconds = 2 hours

for ((i = 1; i <= tries; i++)); do
  out=$(ncli cluster get-domain-fault-tolerance-status type=node)
  values=$(echo "$out" | awk -F: '/Current Fault Tolerance/ {gsub(/ /, "", $2); print $2}')

  # No values means the command failed. Never treat that as healthy
  if [[ -n $values ]] && ! grep -qvE '^[1-9][0-9]*$' <<< "$values"; then
    echo "$(date +%T) healthy"
    exit 0
  fi
  echo "$(date +%T) not healthy yet"
  sleep 60
done

echo "Still not healthy. Don't continue with the next node."
exit 1
```

It checks one thing only. Also look at **Data Resiliency Status** and the alerts in Prism before you go on.

---

## List all VMs with the v4 API

This runs on your own computer, with Python 3 and the `requests` package. It reads all pages and writes a CSV file.

```python
#!/usr/bin/env python3
"""List all AHV VMs from Prism Central as CSV. Read-only."""
import csv
import getpass
import sys

import requests

if len(sys.argv) != 3:
    sys.exit("Usage: list_vms.py <prism-central-name> <user>")
host, user = sys.argv[1:]

session = requests.Session()
session.auth = (user, getpass.getpass())
# If your own authority signed the certificate, point to its file:
# session.verify = "/path/to/ca.pem"

url = f"https://{host}:9440/api/vmm/v4.0/ahv/config/vms"
out = csv.writer(sys.stdout)
out.writerow(["name", "power", "sockets", "cores_per_socket", "memory_gib"])

page = 0
while True:
    reply = session.get(url, params={"$page": page, "$limit": 100}, timeout=60)
    reply.raise_for_status()
    vms = reply.json().get("data") or []
    for vm in vms:
        out.writerow([
            vm.get("name"),
            vm.get("powerState"),
            vm.get("numSockets"),
            vm.get("numCoresPerSocket"),
            round((vm.get("memorySizeBytes") or 0) / 1024**3, 1),
        ])
    if len(vms) < 100:
        break
    page += 1
```

```bash
python3 list_vms.py <prism-central-name> <user> > vms.csv
```

An account with the **Virtual Machine Viewer** role is enough.

| Error | Meaning |
|---|---|
| Certificate error | Your computer doesn't trust the certificate. Set `session.verify` to your authority's file. Don't turn the check off |
| 401 | Wrong user or password |
| 403 | The account has no role for VMs |
| 404 | Prism Central is too old for this API version |

---

## Verify

Compare the number of lines in the CSV file, minus the header, with the number of VMs in Prism Central. If it's lower, the account can't see all VMs.

---

## Sources

- [Nutanix v4 API reference](https://developers.nutanix.com/)
- [Command reference for AOS 7.3](https://portal.nutanix.com/page/documents/details?targetId=Command-Ref-AOS-v7_3)

## See also

- [Nutanix — Health Checks](../health-checks/)
- [Nutanix — Integrations](../../architecture/integrations/)
