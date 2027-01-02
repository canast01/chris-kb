---
tags:
  - netapp
  - operations
description: "Two read-only scripts: check Keystone usage against committed capacity, and check the health of the Keystone Collector."
---
# NetApp Keystone — Scripts

<div class="kb-summary">
Two read-only scripts: one for usage, one for the Collector.

*Applies to: NetApp Keystone STaaS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
r: "Run the check"
q: "Result?" {shape: diamond}
o: "0: OK"
p: "2: above capacity,\nor Collector sick"
u: "3: UNKNOWN.\nAlso a problem"
r -> q
q -> o
q -> p
q -> u
```
## Before you begin

Both scripts only read data. They return these codes:

| Code | Meaning |
|---|---|
| 0 | OK |
| 2 | Usage is above committed capacity, or the Collector is unhealthy |
| 3 | **UNKNOWN:** the check failed, or data is missing or unclear |

**Alert on 2 and 3.** Don't treat 3 as healthy.

!!! note "What was tested"
    Both scripts passed **82 checks** with test data, a local test server and a fake
    `curl`. The Python script was tested with Python 3.9 and 3.14, and the shell script
    with Bash 3.2. **Real sign-in, NetApp's certificate, live usage data and a real
    Collector weren't tested.**

!!! danger "Delete copies of the old scripts"
    The Windows scripts **turned off certificate checks and then sent the client secret**.
    If you used one, ask your security team whether to replace the secret. They could also
    report success when no subscriptions were found. The volume audit put the ONTAP
    password on the command line and turned off SSH host checks, so **change that password
    if you used it**. Its QoS advice doesn't apply to current Keystone, so it wasn't
    replaced.

## Keystone usage

This replaces the old Python and Windows scripts. It checks that:

- Every subscription you expect is listed
- The subscription count matches, and every service level has valid usage
- The usage isn't older than the limit you choose
- Each service level's usage isn't above its committed capacity

It **doesn't** check burst limits or costs. Above committed capacity means you're using
burst, which may be expected. It won't follow redirects, so your token isn't sent to
another server.

Save this as `keystone_usage.py`:

```python
#!/usr/bin/env python3
"""Read-only check of current Keystone usage. Needs Python 3.9 or later, no extra packages.

Returns 0 (within committed capacity), 2 (above it) or 3 (UNKNOWN).
"""
import argparse
import getpass
import json
import math
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

URL = "https://api.activeiq.netapp.com/v1/keystone/customer/consumption-details"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Stop the token from being sent to another server."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(customer, token):
    query = urllib.parse.urlencode({"type": "customer", "id": customer})
    request = urllib.request.Request(
        URL + "?" + query,
        headers={"accept": "application/json", "authorizationToken": token},
    )
    opener = urllib.request.build_opener(NoRedirect)
    with opener.open(request, timeout=60) as reply:
        if reply.status != 200:
            raise ValueError("the API didn't return HTTP 200")
        return json.load(reply)


def number(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"{name} is missing or isn't a number")
    result = float(value)
    if not math.isfinite(result) or result < 0:
        raise ValueError(f"{name} isn't a valid number")
    return result


def text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} is missing")
    return value.strip()


def check(data, expected, max_age_hours, now):
    """Return (rows, over). Raise an error if any data is missing or unclear."""
    result = data["result"]
    records = result["records"]
    if not isinstance(records, list) or not records:
        raise ValueError("no subscriptions were returned")
    if number(result["returned_records"], "returned_records") != len(records):
        raise ValueError("the number of subscriptions doesn't match returned_records")
    rows, seen, over = [], set(), False
    for record in records:
        sub = text(record["subscription"]["number"], "subscription number")
        if sub in seen:
            raise ValueError(f"subscription {sub} is listed more than once")
        seen.add(sub)
        levels = record["service_levels"]
        if not isinstance(levels, list) or not levels:
            raise ValueError(f"subscription {sub} has no service levels")
        for level in levels:
            name = text(level["name"], "service level name")
            committed = number(level["committed_tib"], "committed_tib")
            used = number(level["consumed_tib"], "consumed_tib")
            stamp = text(level["consumed_timestamp_utc"], "consumed_timestamp_utc")
            when = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
            age = now - when
            if age < timedelta(minutes=-5):
                raise ValueError(f"{sub} {name}: the usage time is in the future")
            if age > timedelta(hours=max_age_hours):
                raise ValueError(f"{sub} {name}: the usage data is too old ({stamp})")
            above = used > committed
            over = over or above
            rows.append((sub, name, committed, used, "ABOVE" if above else "OK"))
    missing = sorted(set(expected) - seen)
    if missing:
        raise ValueError("missing subscriptions: " + ", ".join(missing))
    return rows, over


def hours(value):
    result = float(value)
    if not 0 < result <= 8760:
        raise argparse.ArgumentTypeError("use a number above 0, up to 8760")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--customer", required=True, help="Keystone customer ID")
    parser.add_argument("--expect", required=True, action="append",
                        help="subscription you expect; repeat for each one")
    parser.add_argument("--max-age-hours", required=True, type=hours,
                        help="oldest usage data you'll accept")
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:
        return 0 if stop.code == 0 else 3
    try:
        token = getpass.getpass("Access token: ").strip()
        if not token:
            raise ValueError("no access token was entered")
        data = fetch(args.customer, token)
        rows, over = check(data, args.expect, args.max_age_hours,
                           datetime.now(timezone.utc))
    except Exception as error:
        print(f"UNKNOWN: {type(error).__name__}: {error}", file=sys.stderr)
        return 3
    for sub, name, committed, used, status in rows:
        print(f"{status:5}  {sub}  {name}: {used:.2f} of {committed:.2f} TiB used")
    print("ABOVE COMMITTED CAPACITY" if over else "OK")
    return 2 if over else 0


if __name__ == "__main__":
    sys.exit(main())
```

### Run the usage check

You need Python 3.9 or later, your customer ID, the subscription numbers and an **access
token** from Digital Advisor. **Don't enter the refresh token.** NetApp doesn't give a
limit for how old usage can be, so choose one. Repeat `--expect` for each subscription:

```bash
python3 keystone_usage.py --customer <customer-id> --max-age-hours <hours> \
  --expect <subscription-1> --expect <subscription-2>
```

```text title="Example output (test data)"
ABOVE  A1  Extreme: 120.00 of 100.00 TiB used
OK     B2  Standard: 40.00 of 100.00 TiB used
ABOVE COMMITTED CAPACITY
```

On Windows, use `python` and put the whole command on one line. Enter the token when asked.
It isn't shown or put on the command line. **You enter it each time, so this script isn't
for unattended scheduled jobs.** If the script can't read the usage time NetApp returns, it
reports UNKNOWN. Source: [usage API](https://docs.netapp.com/us-en/keystone-staas/rest-api/get-customer-consumption.html)

## Collector health

Save this as `collector_health.sh` **on the Collector**:

```bash
#!/usr/bin/env bash
# Read-only Keystone Collector health check. Run it on the Collector.
# Returns 0 (healthy), 2 (unhealthy) or 3 (UNKNOWN).
set -u

if ! reply=$(curl -q -sS --noproxy '*' --max-time 15 -w '\n%{http_code}' \
    http://127.0.0.1:7777/uber/health); then
    echo "UNKNOWN: the health check failed" >&2
    exit 3
fi

code=${reply##*$'\n'}
body=${reply%$'\n'*}
healthy='"is_healthy"[[:space:]]*:[[:space:]]*true[[:space:]]*[,}]'

case "$code" in
    200)
        if [[ $body =~ $healthy ]]; then
            echo "OK: $body"
            exit 0
        fi
        echo "UNKNOWN: HTTP 200, but is_healthy isn't true: $body" >&2
        exit 3
        ;;
    503)
        echo "UNHEALTHY: $body"
        exit 2
        ;;
    403)
        echo "UNKNOWN: this computer isn't on the allow list" >&2
        exit 3
        ;;
    *)
        echo "UNKNOWN: unexpected HTTP code $code" >&2
        exit 3
        ;;
esac
```

Official help: [NetApp Keystone, monitor health](https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html).

Run it with `bash collector_health.sh`. Even if it says OK, it doesn't prove that uploads
are working. Check the `ks-collector` log for `201 Created`. On the vSphere Collector,
**check with NetApp before you add scripts or scheduled jobs**. Source: [health and logs](https://docs.netapp.com/us-en/keystone-staas/installation/monitor-health.html)

To **save** usage data as a file, follow the [report steps](procedures.md#generate-a-consumption-report).

## Verify

- The Collector answers with `200`, and its log shows uploads
- The usage is newer than the last change
- Subscriptions and committed capacity match your agreement

## See also

- [CLI Reference](cli-reference.md)
- [Health Checks](health-checks.md)
- [Procedures](procedures.md)
