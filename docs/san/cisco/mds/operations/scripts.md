---
tags:
  - operations
  - san
---
# Cisco MDS 9000 — Operations Scripts

*Applies to: Cisco MDS / NX-OS*
![Cisco MDS 9000 — Operations Scripts](../../../../assets/san-cisco-mds-operations-scripts.svg)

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

```text title="Example output (test data)"
(no output: the scripts below use this file)
```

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

Run it once to save a baseline, then schedule it with cron. Alert on exit codes **1** and **3**:

```text
crontab -e
```
```text
*/15 * * * * MDS_HOST=<ip> MDS_USER=<user> STATE_DIR=<private-folder> python3 /opt/scripts/mds_interface_errors.py
```
```yaml
---
# mds_backup.yml
# Usage: ansible-playbook -i inventory mds_backup.yml
# Inventory group: cisco_mds
# Required vars: mds_user, backup_path

- name: Cisco MDS — Configuration Backup
  hosts: cisco_mds
  gather_facts: false
  vars:
    mds_user: admin
    backup_path: /backups/mds
    date_stamp: "{{ lookup('pipe', 'date +%Y%m%d_%H%M%S') }}"
    local_tmp: "/tmp/mds_backup_{{ inventory_hostname }}_{{ date_stamp }}"

  tasks:

    - name: Create local temp directory
      ansible.builtin.file:
        path: "{{ local_tmp }}"
        state: directory
        mode: "0750"
      delegate_to: localhost

    - name: Capture running configuration
      ansible.builtin.raw: show running-config
      register: running_config
      # Stop if the output isn't a complete-looking MDS configuration
      failed_when: >-
        running_config.rc != 0 or
        'version ' not in running_config.stdout or
        'vsan database' not in running_config.stdout

    - name: Save running-config to local file
      ansible.builtin.copy:
        content: "{{ running_config.stdout }}"
        dest: "{{ local_tmp }}/running-config.txt"
      delegate_to: localhost

    - name: Capture NX-OS version
      ansible.builtin.raw: show version
      register: show_version

    - name: Save version output
      ansible.builtin.copy:
        content: "{{ show_version.stdout }}"
        dest: "{{ local_tmp }}/version.txt"
      delegate_to: localhost

    - name: Capture active zoneset (all VSANs)
      ansible.builtin.raw: show zoneset active
      register: zoneset_active
      failed_when: >-
        zoneset_active.rc != 0 or 'zoneset name' not in zoneset_active.stdout

    - name: Save zoneset output
      ansible.builtin.copy:
        content: "{{ zoneset_active.stdout }}"
        dest: "{{ local_tmp }}/zoneset-active.txt"
      delegate_to: localhost

    - name: Archive outputs to backup server
      ansible.builtin.archive:
        path: "{{ local_tmp }}"
        dest: "{{ backup_path }}/{{ inventory_hostname }}_backup_{{ date_stamp }}.tar.gz"
        format: gz
      delegate_to: localhost

    - name: Report completion
      ansible.builtin.debug:
        msg: "Backup complete: {{ backup_path }}/{{ inventory_hostname }}_backup_{{ date_stamp }}.tar.gz"
```
```text
[cisco_mds]
mds1 ansible_host=192.168.1.20
mds2 ansible_host=192.168.1.21
```
```text
ansible-playbook -i inventory mds_backup.yml
```
```batch
@echo off
REM mds-health.bat — Cisco MDS health check via SSH (plink)
REM Uses plink.exe (from PuTTY) for SSH. Download: https://www.putty.org
REM
REM FIRST-TIME SETUP — Accept SSH fingerprint (run once):
REM   plink.exe -ssh admin@YOUR_MDS_IP
REM   Type 'y' to accept the fingerprint, then Ctrl+C.

set MDS_HOST=192.168.1.20
set SSH_USER=admin
set PLINK=plink.exe

echo.
echo === Cisco MDS Health Check ===
echo Switch: %MDS_HOST%
echo.

echo ----------------------------------------
echo SOFTWARE VERSION AND UPTIME (show version)
echo ----------------------------------------
%PLINK% -ssh -l %SSH_USER% -batch %MDS_HOST% "show version"
if %ERRORLEVEL% neq 0 (
    echo ERROR: Could not connect to %MDS_HOST%.
    echo Check: 1) hostname is correct, 2) SSH is enabled on the switch,
    echo        3) you have accepted the SSH fingerprint (run plink manually once).
    exit /b 1
)

echo.
echo ----------------------------------------
echo INTERFACE STATUS (show interface brief)
echo ----------------------------------------
%PLINK% -ssh -l %SSH_USER% -batch %MDS_HOST% "show interface brief"

echo.
echo ----------------------------------------
echo LOGGED-IN DEVICES (show flogi database)
echo ----------------------------------------
%PLINK% -ssh -l %SSH_USER% -batch %MDS_HOST% "show flogi database"

echo.
echo ----------------------------------------
echo ACTIVE ZONE CONFIGURATION (show zoneset active)
echo ----------------------------------------
%PLINK% -ssh -l %SSH_USER% -batch %MDS_HOST% "show zoneset active"

echo.
echo ----------------------------------------
echo LAST 20 LOG ENTRIES (show logging last 20)
echo ----------------------------------------
%PLINK% -ssh -l %SSH_USER% -batch %MDS_HOST% "show logging last 20"

echo.
echo ----------------------------------------
echo CPU AND MEMORY (show system resources)
echo ----------------------------------------
%PLINK% -ssh -l %SSH_USER% -batch %MDS_HOST% "show system resources"

echo.
echo Done.
```
```text
plink.exe -ssh admin@192.168.1.20
```
```bash
cd C:\Users\YourName\Desktop
mds-health.bat
```
```powershell
# mds-port-report.ps1
# Usage: .\mds-port-report.ps1 -MdsHost <IP> -SshUser <user> -PlinkPath <path>
# Requires: plink.exe from PuTTY (https://www.putty.org)
# FIRST-TIME: run  plink.exe -ssh admin@<IP>  and accept the fingerprint.

param(
    [Parameter(Mandatory)][string]$MdsHost,
    [string]$SshUser   = "admin",
    [string]$PlinkPath = "plink.exe"
)

function Invoke-Plink {
    param([string]$Command)
    $output = & $PlinkPath -ssh -l $SshUser -batch $MdsHost $Command 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: plink failed for command: $Command" -ForegroundColor Red
        Write-Host "Make sure you have accepted the SSH fingerprint by running plink manually once." -ForegroundColor Yellow
        exit 1
    }
    return $output
}

Write-Host ""
Write-Host "=== Cisco MDS Port Report ===" -ForegroundColor Cyan
Write-Host "Switch : $MdsHost"
Write-Host "Date   : $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
Write-Host ""

# --- Collect interface brief ---
Write-Host "Collecting interface status..." -ForegroundColor DarkYellow
$intfLines = Invoke-Plink "show interface brief"

# --- Collect FLOGI database ---
Write-Host "Collecting FLOGI database..." -ForegroundColor DarkYellow
$flogiLines = Invoke-Plink "show flogi database"

# --- Parse interface brief ---
# Example line: fc1/1    1    up      F      8000  auto  on    0x010200
$interfaces = @()
foreach ($line in $intfLines) {
    if ($line -match '^(fc\d+/\d+)\s+(\d+)\s+(up|down|trunking|isolated)\s+(\S+)\s+(\S+)') {
        $interfaces += [PSCustomObject]@{
            Interface = $Matches[1]
            VSAN      = $Matches[2]
            State     = $Matches[3]
            Mode      = $Matches[4]
            Speed     = $Matches[5]
            WWPN      = ""
        }
    }
}

# --- Parse FLOGI database to get connected WWPNs per interface ---
# Example: fc1/1     10    0x010200  20:00:00:25:b5:00:00:01  20:00:00:25:b5:00:00:01
$flogiMap = @{}
foreach ($line in $flogiLines) {
    if ($line -match '^(fc\d+/\d+)\s+\d+\s+0x[0-9a-fA-F]+\s+([0-9a-fA-F:]{23})') {
        $flogiMap[$Matches[1]] = $Matches[2]
    }
}

# --- Enrich interface data with WWPN ---
foreach ($intf in $interfaces) {
    if ($flogiMap.ContainsKey($intf.Interface)) {
        $intf.WWPN = $flogiMap[$intf.Interface]
    }
}

# --- Print report ---
Write-Host ""
Write-Host ("{0,-10} {1,-6} {2,-10} {3,-8} {4,-8} {5}" -f `
    "Interface", "VSAN", "State", "Mode", "Speed", "Connected WWPN")
Write-Host ("-" * 72)

$downCount = 0
foreach ($intf in $interfaces | Sort-Object Interface) {
    $isDown = ($intf.State -eq "down") -or ($intf.State -eq "isolated")
    $color  = if ($isDown) { "Red" } else { "Green" }
    if ($isDown) { $downCount++ }

    $wwpnDisplay = if ($intf.WWPN) { $intf.WWPN } else { "(no device)" }
    Write-Host ("{0,-10} {1,-6} {2,-10} {3,-8} {4,-8} {5}" -f `
        $intf.Interface, $intf.VSAN, $intf.State, $intf.Mode, $intf.Speed, $wwpnDisplay) -ForegroundColor $color
}

Write-Host ""
if ($downCount -gt 0) {
    Write-Host "RESULT: $downCount interface(s) are DOWN or ISOLATED (shown in red)." -ForegroundColor Red
} else {
    Write-Host "RESULT: All FC interfaces are up." -ForegroundColor Green
}
```
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```
```bash
cd C:\Users\YourName\Desktop
.\mds-port-report.ps1 -MdsHost 192.168.1.20 -SshUser admin -PlinkPath "C:\Program Files\PuTTY\plink.exe"
```

```text title="Expected output"
Connecting to MDS switch 192.168.1.20...
SSH connection established as admin
Retrieving port statistics...
Port    Status    Speed      WWN                    Alias
fc1/1   online    16Gbps     50:00:09:73:48:2a:b1:01 ESXi-Host-01
fc1/2   online    16Gbps     50:00:09:73:48:2a:b1:02 ESXi-Host-02
fc1/3   online    16Gbps     50:00:09:73:48:2a:b1:03 Storage-Array-01
fc1/4   offline   unknown    50:00:09:73:48:2a:b1:04 (not connected)
fc1/5   online    8Gbps      50:00:09:73:48:2a:b1:05 Legacy-SAN-Device
...
Report generated: C:\Users\YourName\Desktop\mds-port-report-20240115-143022.csv
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `plink.exe: unable to open connection to '192.168.1.20' port 22: Network error: Connection refused` | Verify the MDS switch is reachable and SSH is enabled on port 22 using `ping 192.168.1.20` and check the switch's SSH configuration. |
    | `Permission denied (publickey,password)` | Confirm the SSH credentials are correct and the admin user has SSH access enabled on the MDS switch. |
    | `The file 'C:\Program Files\PuTTY\plink.exe' cannot be found` | Install PuTTY or correct the `-PlinkPath` parameter to point to the actual plink.exe location. |
```bash
#!/bin/bash
# mds_daily_check.sh — run the health check and save the result
# Usage: the same settings as mds_fabric_health.sh, plus REPORT_DIR=<folder>
set -u
: "${MDS_HOST:?set MDS_HOST}" "${REPORT_DIR:?set REPORT_DIR}"
REPORT="$REPORT_DIR/${MDS_HOST}_$(date +%Y%m%d_%H%M%S).txt"
mkdir -p "$REPORT_DIR" && : > "$REPORT" || { echo "UNKNOWN: cannot write $REPORT" >&2; exit 3; }
bash "$(dirname "$0")/mds_fabric_health.sh" > "$REPORT" 2>&1
RC=$?
cat "$REPORT"
echo "Saved: $REPORT"
case $RC in 0|2) exit "$RC" ;; *) exit 3 ;; esac
```

```text title="Example output (test data)"
switch=sw1 cpu_pct=9 logins=2 problems=0
Also review 'show logging last 50' and 'show environment' yourself.
Saved: <report-folder>/sw1_20261129_041633.txt
```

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

```text title="Example output (test data)"
Saved: <baseline-file>
   2 login
   2 port
   1 zoneset
```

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

```bash
#!/bin/bash
# mds_health_check.sh — for a monitoring tool. Uses the same settings and exit codes
# as mds_fabric_health.sh. Alert on 2 (problem) AND 3 (UNKNOWN).
exec bash "$(dirname "$0")/mds_fabric_health.sh"
```

```text title="Example output (test data)"
UNKNOWN: no valid output from 'show interface brief' on sw1
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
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

- [Mds — Procedures](../procedures/)
- [Mds — CLI Reference](../cli-reference/)
- [Mds — Health Checks](../health-checks/)
