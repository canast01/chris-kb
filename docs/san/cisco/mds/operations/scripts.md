---
tags:
  - san
  - operations
description: "Tested scripts that only read from a Cisco MDS switch: health check, growing errors, backup, and a comparison before and after a change."
---
# Cisco MDS — Scripts

<div class="kb-summary">
Scripts that check and back up your switches. They change nothing.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: right
c: "Your server\nSSH key"
s: "MDS switch\nshow commands"
f: "Files on\nyour server"
c -> s: "asks"
s -> c: "answers"
c -> f: "saves"
```

!!! note "What was checked"
    All scripts were run against a **stand-in for the switch**, in 32 tests: good output, bad output, no connection and missing permission. **They weren't run on a real switch.** Try them on a test switch first, because the output can differ between versions.
## Before you begin

- **Access:** an account with an SSH key. `network-operator` is enough, except for the backup
- **Changes:** nothing here changes a setting on the switch
- **Names:** replace anything in `<angle_brackets>`, and the example VSANs, ports and names, with your own
- **Host key:** connect once by hand, compare the key with the one on the console, and accept it. The scripts refuse unknown switches
- **Folder:** keep all files in one folder

To add your SSH key to an account on the switch:

```text
configure terminal
username <name> sshkey ssh-rsa <public-key>
end
```

**What the scripts return:** `0` is good, `3` means "couldn't check". **Treat 3 as a problem**, because it isn't the same as good.

## The Shared Part

Save this as `mds_common.sh`. The shell scripts below need it.

```bash
#!/bin/bash
# mds_common.sh — shared code. Keep it in the same folder as the scripts below.
# Needs SSH key login, and the switch's host key already in known_hosts.
: "${MDS_HOST:?set MDS_HOST}" "${MDS_USER:?set MDS_USER}"

# Usage: fetch <command> <pattern that must be in valid output>
fetch() {
  local out
  if ! out=$(ssh -n -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=10 \
      -o ServerAliveInterval=10 -o ServerAliveCountMax=3 \
      "${MDS_USER}@${MDS_HOST}" "$1") || ! grep -Eqi "$2" <<< "$out"; then
    echo "UNKNOWN: no valid output from '$1' on ${MDS_HOST}" >&2
    return 1
  fi
  printf '%s\n' "${out//$'\r'/}"
}

# List the ports that are up, the devices logged in, and the active zonesets
snapshot() {
  local intf flogi zones
  intf=$(fetch "show interface brief" '^fc[0-9]') || return 1
  flogi=$(fetch "show flogi database" 'flogi|INTERFACE') || return 1
  zones=$(fetch "show zoneset active" 'zoneset') || return 1
  {
    awk '/^fc/ && ($5 == "up" || $5 == "trunking") {print "port", $1}' <<< "$intf"
    awk '/^(fc|port-channel|vfc)/ {print "login vsan", $2, $4}' <<< "$flogi"
    awk '/^zoneset name/ {print "zoneset", $3, $4, $5}' <<< "$zones"
  } | sort -u
}
```

## Check the Switch

It checks the ports that you name, the zoneset and the CPU.

```bash
#!/bin/bash
# mds_fabric_health.sh — read-only health check
# Usage: MDS_HOST=<ip> MDS_USER=<user> EXPECTED_UP="fc1/1 fc1/2" ./mds_fabric_health.sh
# EXPECTED_UP lists the ports that should be up. Unused ports can also show as "down".
# Exit codes: 0 = OK, 2 = problem found, 3 = UNKNOWN (could not check)
set -u
: "${EXPECTED_UP:?list the ports that should be up}"
. "$(dirname "$0")/mds_common.sh" || exit 3

INTF=$(fetch "show interface brief" '^fc[0-9]') || exit 3
FLOGI=$(fetch "show flogi database" 'flogi|INTERFACE') || exit 3
ZONES=$(fetch "show zoneset active" 'zoneset') || exit 3
RES=$(fetch "show system resources" '[0-9.]+% idle') || exit 3
PROBLEMS=0

for PORT in $EXPECTED_UP; do
  STATUS=$(awk -v p="$PORT" '$1 == p {print $5; exit}' <<< "$INTF")
  case "$STATUS" in
    up|trunking) ;;
    *) echo "[PROBLEM] $PORT: ${STATUS:-not found}"; PROBLEMS=1 ;;
  esac
done

if ! grep -Eq '^zoneset name' <<< "$ZONES"; then
  echo "[PROBLEM] No active zoneset"; PROBLEMS=1
fi

CPU=$(awk '/CPU states/ && match($0, /[0-9.]+% idle/) {print int(100 - substr($0, RSTART)); exit}' <<< "$RES")
case "$CPU" in ''|*[!0-9]*) echo "UNKNOWN: could not read the CPU use" >&2; exit 3 ;; esac
if [ "$CPU" -gt 70 ]; then echo "[PROBLEM] CPU at ${CPU}%"; PROBLEMS=1; fi

LOGINS=$(grep -Ec '^(fc|port-channel|vfc)' <<< "$FLOGI")
echo "switch=$MDS_HOST cpu_pct=$CPU logins=$LOGINS problems=$PROBLEMS"
echo "Also review 'show logging last 50' and 'show environment' yourself."
[ "$PROBLEMS" -eq 0 ] || exit 2
```

```text title="Example output (test data)"
switch=sw1 cpu_pct=9 logins=2 problems=0
Also review 'show logging last 50' and 'show environment' yourself.
```

## Find Growing Errors

It saves the counters, and compares them with the last run.

```python
#!/usr/bin/env python3
# mds_interface_errors.py - report error counters that went up since the last run
# Usage: MDS_HOST=<ip> MDS_USER=<user> STATE_DIR=<private-folder> python3 mds_interface_errors.py
# Needs SSH key login, and the switch's host key already in known_hosts.
# Exit codes: 0 = OK, or BASELINE saved (nothing to compare yet)
#             1 = errors went up, 3 = UNKNOWN (the old counts are kept)

import json
import os
import re
import subprocess
import sys
import tempfile

LIMIT = 100  # EXAMPLE: report an increase of this many or more. Set your own.
SINGLE = ["invalid CRC/FCS", "timeout discards", "credit loss", "link failures",
          "sync losses", "signal losses"]


def unknown(reason):
    print(f"UNKNOWN: {reason}", file=sys.stderr)
    sys.exit(3)


def parse(text):
    """Return {port: {counter: value}} from 'show interface'"""
    ports, port, direction = {}, None, None
    for line in text.replace("\r", "").split("\n"):
        header = re.match(r"(\S+) is ", line)
        if header:
            name = header[1]
            port = ports.setdefault(name, {}) if re.fullmatch(r"fc\d+/\d+", name) else None
            direction = None
        if port is None:
            continue
        frames = re.search(r"\d+ frames (input|output)", line)
        if frames:
            direction = frames[1]
        both = re.search(r"(\d+) discards,\s*(\d+) errors", line)
        if both and direction:
            port[f"{direction} discards"] = int(both[1])
            port[f"{direction} errors"] = int(both[2])
        for counter in SINGLE:
            found = re.search(rf"(\d+) {re.escape(counter)}", line)
            if found:
                port[counter] = int(found[1])
    return ports


def main():
    try:
        host, user, folder = (os.environ[k] for k in ("MDS_HOST", "MDS_USER", "STATE_DIR"))
    except KeyError as e:
        unknown(f"set {e}")
    if not re.fullmatch(r"[\w.:-]+", host) or host.startswith("-"):
        unknown("MDS_HOST is not valid")
    path = os.path.join(folder, f"mds_errors_{host}.json")

    try:
        result = subprocess.run(
            ["ssh", "-n", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
             "-o", "ConnectTimeout=10", "-l", user, host, "show interface"],
            capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        unknown(e)
    ports = parse(result.stdout)
    if result.returncode != 0 or not ports or any(
            "input errors" not in c or "output errors" not in c for c in ports.values()):
        unknown(f"could not read every port's counters: {result.stderr.strip()}")

    old = None
    try:
        if os.path.exists(path):
            with open(path) as f:
                old = json.load(f)
            gone = [(p, n) for p in old for n in old[p] if n not in ports.get(p, {})]
            if gone:
                unknown(f"counters missing since the last run: {gone[:5]}. "
                        f"If this is expected, move {path} to start again.")
    except (OSError, ValueError, TypeError, AttributeError) as e:
        unknown(f"could not read the saved counts: {e}")

    alerts = []
    for port, counters in ports.items():
        for name, value in counters.items():
            before = (old or {}).get(port, {}).get(name)
            if before is None:
                continue
            if value < before:
                print(f"RESET  {port} {name}: was {before}, now {value}")
            elif value - before >= LIMIT:
                alerts.append(f"ERRORS {port} {name}: up by {value - before}")

    # Write a temporary file first, so a failed save can't wipe the old counts
    try:
        with tempfile.NamedTemporaryFile("w", dir=folder, delete=False) as f:
            json.dump(ports, f)
        os.replace(f.name, path)
    except OSError as e:
        unknown(f"could not save the counts: {e}")

    if alerts:
        print("\n".join(alerts))
    elif old is None:
        print(f"BASELINE: saved counts for {len(ports)} ports. Nothing to compare yet.")
    else:
        print(f"OK: checked {len(ports)} ports")
    return 1 if alerts else 0


if __name__ == "__main__":
    sys.exit(main())
```

```text title="Example output (test data)"
ERRORS fc1/1 invalid CRC/FCS: up by 500
```

The first run only saves the numbers. Then run it every 15 minutes with cron, and send an alert for `1` and `3`:

```text
*/15 * * * * MDS_HOST=<ip> MDS_USER=<user> STATE_DIR=<private-folder> python3 /opt/scripts/mds_interface_errors.py
```

## Back Up the Settings

It keeps a backup **only if every part is complete**.

```bash
#!/bin/bash
# mds_backup.sh — copy the switch's settings to this server (read-only on the switch)
# Usage: MDS_HOST=<ip> MDS_USER=<user> BACKUP_DIR=<private-folder> ./mds_backup.sh
# The account must be allowed to run "show running-config". The network-operator role is not.
# Exit codes: 0 = complete backup saved, 3 = no backup (nothing incomplete is kept)
set -u
umask 077   # the files contain password hashes
: "${BACKUP_DIR:?set BACKUP_DIR}"
. "$(dirname "$0")/mds_common.sh" || exit 3

FINAL="$BACKUP_DIR/${MDS_HOST}_$(date +%Y%m%d_%H%M%S)"
[ ! -e "$FINAL" ] || { echo "UNKNOWN: $FINAL already exists" >&2; exit 3; }
TMP=$(mktemp -d "$BACKUP_DIR/.partial.XXXXXX") || exit 3
trap 'rm -rf "$TMP"' EXIT

fetch "show running-config" '^version ' > "$TMP/running-config.txt" || exit 3
grep -q '^vsan database' "$TMP/running-config.txt" || { echo "UNKNOWN: the configuration is incomplete" >&2; exit 3; }
fetch "show version" 'NX-OS|system:' > "$TMP/version.txt" || exit 3
fetch "show zoneset active" 'zoneset' > "$TMP/zoneset-active.txt" || exit 3
fetch "show device-alias database" 'device-alias|entries' > "$TMP/device-alias.txt" || exit 3
fetch "show flogi database" 'flogi|INTERFACE' > "$TMP/flogi.txt" || exit 3

mv "$TMP" "$FINAL" || exit 3
echo "Saved: $FINAL ($(grep -c '' "$FINAL/running-config.txt") lines of settings)"
```

```text title="Example output (test data)"
Saved: /backup/mds/sw1_20261229_020000 (412 lines of settings)
```

Delete old backups yourself, and copy them to a second place.

## Before and After a Change

Save the state before you start:

```bash
#!/bin/bash
# mds_precheck.sh — save the current state before a change
# Usage: MDS_HOST=<ip> MDS_USER=<user> BASELINE=<new-file> ./mds_precheck.sh
# Run the health check too. Exit codes: 0 = saved, 3 = UNKNOWN (do not start the change)
set -u
: "${BASELINE:?set BASELINE to a new file}"
. "$(dirname "$0")/mds_common.sh" || exit 3
[ ! -e "$BASELINE" ] || { echo "UNKNOWN: $BASELINE already exists" >&2; exit 3; }

STATE=$(snapshot) || exit 3
for TYPE in port login zoneset; do
  grep -q "^$TYPE " <<< "$STATE" || { echo "UNKNOWN: no $TYPE data" >&2; exit 3; }
done
printf 'host %s\n%s\n' "$MDS_HOST" "$STATE" > "$BASELINE" || exit 3
echo "Saved: $BASELINE"
grep -v '^host ' "$BASELINE" | cut -d' ' -f1 | sort | uniq -c
```

Compare it afterwards:

```bash
#!/bin/bash
# mds_postcheck.sh — compare the switch with the state saved before the change
# Usage: MDS_HOST=<ip> MDS_USER=<user> BASELINE=<saved-file> ./mds_postcheck.sh
# Exit codes: 0 = nothing missing, 2 = something is missing, 3 = UNKNOWN
set -u
: "${BASELINE:?set BASELINE to the saved file}"
. "$(dirname "$0")/mds_common.sh" || exit 3
grep -Fxq "host $MDS_HOST" "$BASELINE" || { echo "UNKNOWN: not a saved file for $MDS_HOST" >&2; exit 3; }
grep -q '^login ' "$BASELINE" || { echo "UNKNOWN: the saved file is incomplete" >&2; exit 3; }

NOW=$(snapshot) || exit 3
BEFORE=$(grep -v '^host ' "$BASELINE" | sort -u)
MISSING=$(comm -23 <(printf '%s\n' "$BEFORE") <(printf '%s\n' "$NOW"))
NEW=$(comm -13 <(printf '%s\n' "$BEFORE") <(printf '%s\n' "$NOW"))

[ -z "$NEW" ] || { echo "New since the change:"; echo "$NEW"; }
if [ -n "$MISSING" ]; then
  echo "[PROBLEM] Missing since the change:"; echo "$MISSING"
  exit 2
fi
echo "[OK] Every port, login and zoneset name is still there."
echo "This doesn't compare zone members. Also check the host paths."
```

```text title="Example output (test data)"
New since the change:
login vsan 10 21:00:00:00:00:00:00:99
[PROBLEM] Missing since the change:
login vsan 10 21:00:00:00:00:00:00:02
```

It doesn't compare the members of the zones, or the paths on the hosts. Check those yourself.

## Collect Files for a Problem

```bash
#!/bin/bash
# mds_triage.sh — collect information for troubleshooting (read-only)
# Usage: MDS_HOST=<ip> MDS_USER=<user> ./mds_triage.sh
# Exit codes: 0 = everything collected, 3 = something is missing
set -u
umask 077   # the file can contain sensitive information
. "$(dirname "$0")/mds_common.sh" || exit 3
OUT=$(mktemp "${TMPDIR:-/tmp}/mds_triage.XXXXXX") || exit 3
MISSING=0

for CMD in "show version" "show interface brief" "show flogi database" "show zoneset active" \
    "show system resources" "show logging last 100" "show environment"; do
  echo "--- $CMD" >> "$OUT"
  fetch "$CMD" '[^[:space:]]' >> "$OUT" || { echo "MISSING" >> "$OUT"; MISSING=1; }
done

echo "Saved: $OUT"
[ "$MISSING" -eq 0 ] || { echo "UNKNOWN: some information is missing" >&2; exit 3; }
```

```text title="Example output (test data)"
Saved: /tmp/mds_triage.eE4g6f
```

For a Cisco case you need more. See [What to Collect](../troubleshooting/escalation.md#what-to-collect).

## Verify

- Run the health check for a port that you know is down. It must return `2`
- Run it with a wrong switch name. It must return `3`
- Open a backup, and find a zone that you know

## See also

- [Health Checks](health-checks.md)
- [Backup and Restore](backup-restore.md)
- [Access Control](../security/access-control.md)
