---
tags:
  - operations
  - servicenow
---
# ServiceNow — Operations Scripts

```bash
# Set environment variables before running any script
export SN_INSTANCE="https://mycompany.service-now.com"
export SN_USER="api_svc_account"
export SN_PASS="your-password"
```

```csv
username,first_name,last_name,email,title,department,roles
jdoe,John,Doe,jdoe@example.com,Senior Engineer,Infrastructure,itil|catalog
asmith,Alice,Smith,asmith@example.com,Manager,Operations,itil|change_manager
```
```python
#!/usr/bin/env python3
# sn_import_cis.py
# Usage: python3 sn_import_cis.py servers.json

import json
import sys
import os
import requests
from requests.auth import HTTPBasicAuth

INSTANCE = os.environ["SN_INSTANCE"]
AUTH = HTTPBasicAuth(os.environ["SN_USER"], os.environ["SN_PASS"])
HEADERS = {"Content-Type": "application/json", "Accept": "application/json"}

# Staging table name — must have a Transform Map configured in ServiceNow
STAGING_TABLE = "u_import_cmdb_server"

def import_ci(ci: dict) -> list:
    payload = {
        "u_name":          ci["name"],
        "u_ip_address":    ci.get("ip", ""),
        "u_os":            ci.get("os", ""),
        "u_environment":   ci.get("environment", "production"),
        "u_support_group": ci.get("support_group", ""),
        "u_location":      ci.get("location", ""),
        "u_serial_number": ci.get("serial", ""),
        "u_source":        "external_cmdb_sync",
    }
    r = requests.post(
        f"{INSTANCE}/api/now/import/{STAGING_TABLE}",
        json=payload, auth=AUTH, headers=HEADERS, timeout=60
    )
    r.raise_for_status()
    # "result" is a list, with one entry for each transform map
    results = r.json()["result"]
    if not isinstance(results, list) or not results:
        raise RuntimeError("no transform result: check the import set before rerunning")
    return results

def main(json_path: str) -> None:
    with open(json_path) as f:
        servers = json.load(f)

    success, failed = 0, 0
    for ci in servers:
        try:
            results = import_ci(ci)
            statuses = [x.get("status", "unknown") for x in results]
            print(f"  {ci['name']}: {', '.join(statuses)}")
            # Anything else needs checking, including "skipped" and "error"
            if any(s not in ("inserted", "updated", "ignored") for s in statuses):
                print(f"    Check this record: {results}")
                failed += 1
            else:
                success += 1
        except Exception as e:
            print(f"  {ci['name']}: EXCEPTION — {e}")
            failed += 1

    print(f"\nSummary: {success} OK, {failed} to check")
    # A record may have been saved even if it is listed here: check before rerunning
    if failed or not success:
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <servers.json>")
        sys.exit(1)
    main(sys.argv[1])
```
```python
#!/usr/bin/env python3
# sn_export_report.py - export incidents resolved in about the last 7 days to CSV
# The Table API returns JSON or XML, so this script makes the CSV itself.

import csv
import os
import sys
from datetime import date

import requests

INSTANCE = os.environ["SN_INSTANCE"]
AUTH = (os.environ["SN_USER"], os.environ["SN_PASS"])
OUTDIR = os.environ.get("SN_EXPORT_DIR", "/var/exports/servicenow")
LIMIT = 10000
FIELDS = ["number", "short_description", "priority", "state", "resolved_by",
          "resolved_at", "assignment_group", "category"]


def cell(value):
    """Stop spreadsheets from running text as a formula"""
    text = str(value or "")
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


r = requests.get(
    f"{INSTANCE}/api/now/table/incident",
    params={
        # Check that 6 is "Resolved" on your instance
        "sysparm_query": "state=6^resolved_at>=javascript:gs.daysAgoStart(7)^ORDERBYnumber",
        "sysparm_fields": ",".join(FIELDS),
        "sysparm_limit": LIMIT,
        "sysparm_display_value": "all",
        "sysparm_exclude_reference_link": "true",
    },
    auth=AUTH, headers={"Accept": "application/json"}, timeout=120)
r.raise_for_status()
rows = r.json()["result"]

if len(rows) >= LIMIT:
    sys.exit("ERROR: the limit was reached, so the export would be incomplete")
# ServiceNow can ignore an invalid filter, so check the results too
if any(row["state"]["value"] != "6" or not row["resolved_at"]["value"] for row in rows):
    sys.exit("ERROR: the filter was not applied. Nothing was saved.")

os.makedirs(OUTDIR, exist_ok=True)
outfile = os.path.join(OUTDIR, f"incidents_{date.today():%Y%m%d}.csv")
with open(outfile + ".tmp", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(FIELDS)
    for row in rows:
        writer.writerow([cell(row[name]["display_value"]) for name in FIELDS])
os.replace(outfile + ".tmp", outfile)
print(f"Exported {len(rows)} records to {outfile}")
```
```python
#!/usr/bin/env python3
# sn_bulk_close_incidents.py - close old, unassigned P4 incidents
# Preview (default): python3 sn_bulk_close_incidents.py
# Make the changes:  python3 sn_bulk_close_incidents.py --execute
# Exit codes: 0 = OK, 1 = some failed or were skipped, 2 = stopped, nothing changed

import os
import sys
from datetime import datetime, timedelta, timezone

import requests

INSTANCE = os.environ["SN_INSTANCE"]
AUTH = (os.environ["SN_USER"], os.environ["SN_PASS"])
HEADERS = {"Content-Type": "application/json", "Accept": "application/json"}
URL = f"{INSTANCE}/api/now/table/incident"
DAYS = 90
MAX_RECORDS = 200
FIELDS = "sys_id,number,short_description,priority,active,assigned_to,sys_created_on"

# ServiceNow can IGNORE an invalid condition and return extra records,
# so is_safe() also checks every incident.
QUERY = (
    "priority=4^active=true^assigned_toISEMPTY"
    f"^sys_created_onRELATIVELT@hour@ago@{DAYS * 24}^ORDERBYsys_created_on"
)

# Check the state and close code against your instance before using --execute
CLOSE_PAYLOAD = {
    "state": "7",
    "close_code": "<a valid close code>",
    "close_notes": f"Closed in bulk: P4, unassigned and more than {DAYS} days old.",
}


def is_safe(inc):
    """Check the incident here too. Raw API dates are in UTC."""
    created = datetime.strptime(inc["sys_created_on"], "%Y-%m-%d %H:%M:%S")
    cutoff = datetime.now(timezone.utc) - timedelta(days=DAYS)
    return (inc["priority"] == "4" and inc["active"] == "true"
            and not inc["assigned_to"]
            and created.replace(tzinfo=timezone.utc) < cutoff)


def get(url, **params):
    r = requests.get(url, auth=AUTH, headers=HEADERS, timeout=60,
                     params={"sysparm_fields": FIELDS, "sysparm_display_value": "false", **params})
    r.raise_for_status()
    return r.json()["result"]


def main():
    args = sys.argv[1:]
    if args not in ([], ["--execute"]):
        print("Usage: sn_bulk_close_incidents.py [--execute]")
        return 2
    try:
        incidents = get(URL, sysparm_query=QUERY, sysparm_limit=MAX_RECORDS + 1)
        unsafe = [i["number"] for i in incidents if not is_safe(i)]
    except (requests.RequestException, KeyError, ValueError) as e:
        print(f"STOPPED: could not get a valid incident list: {e}")
        return 2

    if unsafe:
        print(f"STOPPED: the filter returned incidents that don't match: {unsafe[:10]}")
        return 2
    if len(incidents) > MAX_RECORDS:
        print(f"STOPPED: more than {MAX_RECORDS} incidents. Check the filter first.")
        return 2

    print(f"Found {len(incidents)} incidents")
    for inc in incidents:
        print(f"  {inc['number']} ({inc['sys_created_on']} UTC): {inc['short_description']}")
    if not args or not incidents:
        print("Nothing was changed.")
        return 0
    if CLOSE_PAYLOAD["close_code"].startswith("<"):
        print("STOPPED: set a valid close_code first")
        return 2
    if input(f"Type CLOSE {len(incidents)} to continue: ") != f"CLOSE {len(incidents)}":
        print("Cancelled. Nothing was changed.")
        return 2

    closed = problems = 0
    for inc in incidents:
        try:
            # Check again, in case it changed since the list was made
            if not is_safe(get(f"{URL}/{inc['sys_id']}")):
                print(f"  SKIPPED (changed): {inc['number']}")
                problems += 1
                continue
            r = requests.patch(f"{URL}/{inc['sys_id']}", json=CLOSE_PAYLOAD,
                               auth=AUTH, headers=HEADERS, timeout=60)
            r.raise_for_status()
            print(f"  Closed: {inc['number']}")
            closed += 1
        except (requests.RequestException, KeyError, ValueError) as e:
            print(f"  FAILED: {inc['number']}: {e}")
            problems += 1

    print(f"\nClosed: {closed} | Failed or skipped: {problems}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
```
```bash
#!/bin/bash
# sn_mid_status.sh
# Reports MID Server health from ServiceNow instance
# Exit codes: 0 = OK, 1 = problem found, 3 = UNKNOWN (could not check)
set -uo pipefail

INSTANCE="$SN_INSTANCE"

echo "MID Server Status Report — $(date -u '+%Y-%m-%d %H:%M UTC')"
echo "================================================================"

RESPONSE=$(curl -sSf --max-time 60 -u "$SN_USER:$SN_PASS" \
  "$INSTANCE/api/now/table/ecc_agent" \
  -G \
  --data "sysparm_fields=name,status,validated,mid_version,last_refreshed,ip_address" \
  --data "sysparm_display_value=true" \
  --data "sysparm_limit=100" \
  --data "sysparm_exclude_reference_link=true" \
  -H "Accept: application/json") || { echo "UNKNOWN: could not read MID Servers" >&2; exit 3; }

printf '%s' "$RESPONSE" | python3 -c "
import sys, json

# No data, or no MID Servers, must never look healthy
try:
    mids = json.load(sys.stdin)['result']
except (ValueError, KeyError, TypeError):
    mids = None
if not isinstance(mids, list) or not mids:
    print('UNKNOWN: no MID Servers returned. Check the login and its access.', file=sys.stderr)
    sys.exit(3)

issues = 0
for m in mids:
    status = m.get('status', 'unknown')
    validated = m.get('validated', 'false')
    name = m.get('name', 'unknown')
    version = m.get('mid_version', 'unknown')
    last_refresh = m.get('last_refreshed', '')
    ip = m.get('ip_address', '')

    flag = ''
    if status != 'Up':
        flag = '  <<< STATUS NOT UP'
        issues += 1
    elif validated == 'false':
        flag = '  <<< NOT VALIDATED'
        issues += 1

    print(f'  {name:<30} {status:<10} validated={validated:<5} v={version:<15} ip={ip}{flag}')

print()
print(f'Total MID Servers: {len(mids)} | Issues: {issues}')
sys.exit(1 if issues > 0 else 0)
"
```
```text
MID Server Status Report — 2026-05-08 08:00 UTC
================================================================
  mid-lon-prod-01                Up         validated=true  v=8.4.0.123      ip=10.10.1.200
  mid-lon-prod-02                Up         validated=true  v=8.4.0.123      ip=10.10.1.201
  mid-nyc-prod-01                Down       validated=true  v=8.4.0.100      ip=10.20.1.200  <<< STATUS NOT UP

Total MID Servers: 3 | Issues: 1
```

```d2
direction: down

verify: "Verify" {shape: rectangle}

```

## Before you begin

- **Access:** Admin credentials on all affected systems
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

- [Servicenow — Procedures](../procedures/)
- [Servicenow — CLI Reference](../cli-reference/)
- [Servicenow — Health Checks](../health-checks/)
