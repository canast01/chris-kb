---
tags:
  - servicenow
  - operations
description: "ServiceNow scripts: MID Server status, export of resolved incidents, import of CIs and closing old incidents, with preview and checks for each record."
---
# ServiceNow — Operations Scripts

<div class="kb-summary">
Four scripts for regular work. They stop if something is unclear, instead of reporting a false success.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

r: "Read"
c: "Check each record,\nand the number"
p: "Preview"
y: "A person\nconfirms"
w: "Change, and\ncheck the answer"
s: "Stop, with\nan error code"

r -> c -> p -> y -> w
c -> s: "unclear"
```

!!! info "What was tested"
    All four ran against a simulated ServiceNow, with wrong passwords, missing fields, hidden records and invalid filters too. **They weren't run on a real instance.** Try them on a test instance first.

## Before you begin

- Python 3 with `requests`, and Bash for the first script.
- A separate account with only the roles it needs. For the first two scripts, reading is enough.
- User and password in `~/.netrc`, protected with `chmod 600`: [Sign in](../cli-reference/index.md#sign-in).

```bash
export SN_INSTANCE="https://<instance>.service-now.com"      # no slash at the end
```

## MID Server status

Only reads. With the expected number, it also notices when one is missing completely.

```bash
#!/bin/bash
# sn_mid_status.sh
# Usage: sn_mid_status.sh [expected number of MID Servers]
# Exit codes: 0 = OK, 1 = problem found, 3 = UNKNOWN (could not check)
set -uo pipefail

INSTANCE="${SN_INSTANCE:?set SN_INSTANCE first}"
EXPECTED="${1:-}"
LIMIT=1000

echo "MID Server Status Report — $(date -u '+%Y-%m-%d %H:%M UTC')"
echo "================================================================"

RESPONSE=$(curl -sSf --max-time 60 --netrc \
  "$INSTANCE/api/now/table/ecc_agent" \
  -G \
  --data "sysparm_fields=name,status,validated,version" \
  --data "sysparm_display_value=false" \
  --data "sysparm_limit=$LIMIT" \
  --data "sysparm_exclude_reference_link=true" \
  -H "Accept: application/json") || { echo "UNKNOWN: could not read MID Servers" >&2; exit 3; }

printf '%s' "$RESPONSE" | python3 -c '
import json, sys

def unknown(text):
    print("UNKNOWN: " + text, file=sys.stderr)
    sys.exit(3)

expected, limit = sys.argv[1], int(sys.argv[2])
# No data, or data that is not complete, must never look healthy
try:
    mids = json.load(sys.stdin)["result"]
except (ValueError, KeyError, TypeError):
    unknown("the answer is not valid")
if not isinstance(mids, list) or not mids:
    unknown("no MID Servers returned. Check the login and its access.")
if len(mids) >= limit:
    unknown("the limit was reached, so the list is not complete")
if any(not m.get(f) for m in mids for f in ("name", "status", "validated")):
    unknown("a field is empty or missing. Check the access of the account.")

issues = 0
for m in sorted(mids, key=lambda m: m["name"]):
    flag = ""
    if m["status"].lower() != "up":
        flag = "  <<< NOT UP"
    elif m["validated"].lower() != "true":
        flag = "  <<< NOT VALIDATED"
    issues += bool(flag)
    print("  {:<30} {:<10} validated={:<10} {}{}".format(
        m["name"], m["status"], m["validated"], m.get("version", ""), flag))

print("\nMID Servers: {} | Problems: {}".format(len(mids), issues))
if expected and int(expected) != len(mids):
    unknown("expected {} MID Servers, but {} were returned".format(expected, len(mids)))
sys.exit(1 if issues else 0)
' "$EXPECTED" "$LIMIT"
```

```bash
bash sn_mid_status.sh 3; echo "exit code: $?"
```

```text title="Example output"
  mid-prod-01                    Up         validated=true       <version>
  mid-prod-02                    Down       validated=true       <version>  <<< NOT UP
  mid-prod-03                    Up         validated=true       <version>

MID Servers: 3 | Problems: 1
exit code: 1
```

In monitoring, **3 means unknown, not OK**. Set an alarm for it too.

## Export resolved incidents

Only reads. Writes a CSV file with the incidents of the last 7 days.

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
AUTH = None  # requests reads user and password from ~/.netrc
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

# Records the account may not read are left out, but they are still counted
total = r.headers.get("X-Total-Count")
if total is None or int(total) != len(rows):
    sys.exit(f"ERROR: {total} records match, but {len(rows)} were returned. Check the access.")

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

```bash
SN_EXPORT_DIR="$HOME/exports" python3 sn_export_report.py
```

It saves nothing if the filter wasn't applied, the limit was reached, or the account can't see all the records. The file contains names, so protect it and delete it when it's no longer needed.

## Import CIs

**Writes.** You need a staging table with a transform map. Test it first with **one** entry.

```python
#!/usr/bin/env python3
# sn_import_cis.py
# Usage: python3 sn_import_cis.py servers.json

import json
import sys
import os
import requests

INSTANCE = os.environ["SN_INSTANCE"]
AUTH = None  # requests reads user and password from ~/.netrc
HEADERS = {"Content-Type": "application/json", "Accept": "application/json"}

# Staging table: must have a Transform Map configured in ServiceNow
STAGING_TABLE = "u_import_cmdb_server"

def import_ci(ci: dict) -> list:
    payload = {
        "u_name":          ci["name"],
        "u_ip_address":    ci.get("ip", ""),
        "u_os":            ci.get("os", ""),
        "u_environment":   ci.get("environment", ""),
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
        name = ci.get("name") or "(no name)"
        try:
            results = import_ci(ci)
            statuses = [x.get("status", "unknown") for x in results]
            print(f"  {name}: {', '.join(statuses)}")
            # Anything else needs checking, including "skipped" and "error"
            if any(s not in ("inserted", "updated", "ignored") for s in statuses):
                print(f"    Check this record: {results}")
                failed += 1
            else:
                success += 1
        except Exception as e:
            print(f"  {name}: EXCEPTION: {e}")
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

```json
[
  {"name": "web01", "ip": "192.0.2.10", "os": "Rocky Linux 9", "environment": "test", "serial": "ABC123"}
]
```

An interrupted run may have saved part of the data. Before you repeat it, check that the transform map finds existing records, for example by serial number. Otherwise you get duplicates.

## Close old incidents

**Changes records, and may send emails to callers.** Get approval from the owner of the process first.

By default it only shows a list. With `--execute`, you have to type in the number. It checks each incident again just before closing it.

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
AUTH = None  # requests reads user and password from ~/.netrc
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
            # A rule on the server can stop the change without an error
            if r.json()["result"]["state"] != CLOSE_PAYLOAD["state"]:
                raise ValueError("the state didn't change")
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

1. Run it without `--execute`, and read the list.
2. Look at a few of the incidents: is it really nobody's?
3. Set `close_code` to a value that exists on your instance.
4. Try it on the test instance, and look at the emails that are sent.
5. Then on production.

There's no undo at the press of a button. Keep the list from the preview.

## Sources

- [Table API](https://www.servicenow.com/docs/r/api-reference/rest-apis/c_TableAPI.html)
- [Import Set API](https://www.servicenow.com/docs/r/api-reference/rest-apis/c_ImportSetAPI.html)

## See also

- [ServiceNow — CLI Reference](../cli-reference/index.md)
- [ServiceNow — Health Checks](../health-checks/index.md)
