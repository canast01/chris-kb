---
tags:
  - operations
  - san
---
# Brocade Fabric OS — Scripts

*Applies to: Brocade FOS 9.x*
![Brocade Fabric OS — Scripts](../../../../assets/san-brocade-fabric-os-operations-scripts.svg)

```bash
#!/bin/bash
# brocade_fabric_health.sh — read-only check; it never clears port counters
# Usage: SWITCH_HOST=<ip> SWITCH_USER=<user> ./brocade_fabric_health.sh
# Needs SSH key login, and the switch's host key already in known_hosts.
# Exit codes: 0 = OK, 2 = problem found, 3 = UNKNOWN (could not check)
set -u

SWITCH_HOST="${SWITCH_HOST:?set SWITCH_HOST}"
SWITCH_USER="${SWITCH_USER:?set SWITCH_USER}"

# Usage: run_cmd <command> <text that must be in valid output>
run_cmd() {
  local out
  if ! out=$(ssh -n -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=10 \
      -o ServerAliveInterval=10 -o ServerAliveCountMax=3 \
      "${SWITCH_USER}@${SWITCH_HOST}" "$1") || ! grep -q "$2" <<< "$out"; then
    echo "UNKNOWN: no valid output from '$1' on ${SWITCH_HOST}" >&2
    return 1
  fi
  printf '%s\n' "$out"
}

SW=$(run_cmd "switchshow" "switchState:") || exit 3
ISL=$(run_cmd "islshow" ".") || exit 3
ERR=$(run_cmd "porterrshow" "enc") || exit 3
PROBLEMS=0

if grep -Eq 'switchState:[[:space:]]+Online' <<< "$SW"; then
  echo "[OK]      Switch is Online"
else
  echo "[PROBLEM] Switch is not Online"; PROBLEMS=1
fi

# No_Module only means that no module is present, so it is not a fault
FAULTS=$(grep -E 'Port_Flt|Hard_Flt|Laser_Flt|Mod_Inv|Mod_Uns' <<< "$SW")
if [ -n "$FAULTS" ]; then
  echo "[PROBLEM] Port faults:"; echo "$FAULTS"; PROBLEMS=1
else
  echo "[OK]      No port fault states"
fi

if grep -q '(incompatible)' <<< "$ISL"; then
  echo "[PROBLEM] Incompatible ISL:"; grep '(incompatible)' <<< "$ISL"; PROBLEMS=1
else
  echo "[OK]      No incompatible ISLs"
fi

echo
echo "Compare these counters with the last run. Rising numbers matter more than totals:"
echo "$ERR"
echo "Also compare fabricshow and islshow with your design: a missing link isn't listed."
[ "$PROBLEMS" -eq 0 ] || exit 2
```

```python
#!/usr/bin/env python3
"""
brocade_isl_utilization.py - show ISLs and one port throughput reading
Usage: SWITCH_HOSTS=sw1,sw2 SWITCH_USER=<user> python3 brocade_isl_utilization.py
Compare each ISL's port in portperfshow with its speed in islshow.
Exit codes: 0 = all switches answered, 3 = at least one could not be checked
"""

import os
import subprocess
import sys

HOSTS = [h.strip() for h in os.environ["SWITCH_HOSTS"].split(",") if h.strip()]
USER = os.environ["SWITCH_USER"]
if not HOSTS:
    sys.exit("SWITCH_HOSTS is empty")

# "-t 0" shows one reading. Without it, portperfshow runs until it is stopped.
COMMANDS = ["islshow", "portperfshow -tx -rx -t 0"]


def ssh_run(host, cmd):
    result = subprocess.run(
        ["ssh", "-n", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
         "-o", "ConnectTimeout=10", f"{USER}@{host}", cmd],
        capture_output=True, text=True, timeout=60)
    if result.returncode != 0 or not result.stdout.strip():
        raise RuntimeError(f"no output from '{cmd}': {result.stderr.strip()}")
    return result.stdout


failed = False
for host in HOSTS:
    print(f"=== {host} ===")
    try:
        for cmd in COMMANDS:
            print(f"--- {cmd}\n{ssh_run(host, cmd)}")
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as e:
        print(f"UNKNOWN: {host}: {e}", file=sys.stderr)
        failed = True

sys.exit(3 if failed else 0)
```
```perl
#!/usr/bin/env perl
# brocade_zoning_audit.pl — read-only zoning check
# Usage: SWITCH_HOST=sw1 SWITCH_USER=<user> perl brocade_zoning_audit.pl
# Needs SSH key login, and the switch's host key already in known_hosts.
# Exit codes: 0 = no findings, 1 = warnings, 2 = critical, 3 = UNKNOWN (could not check)

use strict;
use warnings;

my $host = $ENV{SWITCH_HOST} // '';
my $user = $ENV{SWITCH_USER} // '';
unless ($host =~ /^[\w.:-]+$/ && $user =~ /^[\w.-]+$/) {
    print STDERR "UNKNOWN: set a valid SWITCH_HOST and SWITCH_USER\n";
    exit 3;
}

# Stop if there is no zoning data, so a failed check never looks clean
my $out = `ssh -n -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=10 $user\@$host cfgshow`;
if ($? != 0 || $out !~ /Defined configuration:/) {
    print STDERR "UNKNOWN: no valid output from cfgshow on $host\n";
    exit 3;
}

# Read both sections. Lines may be indented, and members may be on the
# same line as the name or on the lines after it.
my (%data, $section, $list);
for my $line (split /\n/, $out) {
    if ($line =~ /^\s*(Defined|Effective) configuration:/) {
        ($section, $list) = ($1, undef);
        next;
    }
    next unless $section;
    my $rest = $line;
    if ($line =~ /^\s*(cfg|zone|alias):\s*(\S+)\s*(.*)$/) {
        $rest = $3;
        $list = $data{$section}{$1}{$2} = [];
    }
    next unless $list;
    $rest =~ s/\\\s*$//;
    push @$list, grep { length } map { s/^\s+|\s+$//gr } split /;/, $rest;
}

my %zones   = %{ $data{Defined}{zone}   // {} };
my %aliases = %{ $data{Defined}{alias}  // {} };
my %active  = %{ $data{Effective}{zone} // {} };
my $wwn = qr/^[0-9a-fA-F]{2}(:[0-9a-fA-F]{2}){7}$/;
my $dp  = qr/^\d+,\s*\d+$/;
my @findings;

push @findings, "CRIT  No active zoning configuration" unless %{ $data{Effective}{cfg} // {} };
push @findings, "WARN  No zones found: check the cfgshow output by hand" unless %zones;

print "=== Brocade Zoning Audit: $host ===\n";
printf "Zones defined: %d  |  Active zones: %d\n\n", scalar(keys %zones), scalar(keys %active);

for my $zone (sort keys %zones) {
    my @members = @{ $zones{$zone} };
    push @findings, "WARN  Zone '$zone' has fewer than 2 members listed" if @members < 2;
    push @findings, "INFO  Zone not active: $zone" unless exists $active{$zone};

    my $dp_count  = grep { $_ =~ $dp } @members;
    my $wwn_count = grep { $_ =~ $wwn } @members;
    if ($dp_count && $wwn_count) {
        push @findings, "WARN  Zone '$zone' mixes domain,port and WWN members";
    } elsif ($dp_count) {
        push @findings, "INFO  Zone '$zone' uses domain,port members";
    }

    for my $member (@members) {
        next if $member =~ $dp || $member =~ $wwn || exists $aliases{$member};
        push @findings, "CRIT  Zone '$zone' uses an undefined alias: $member";
    }
}

print @findings ? map { "$_\n" } @findings : "No issues found.\n";

# Work out the exit code first: "exit scalar(...) ? 2 : 0" would exit with the count
my $rc = (grep { /^CRIT/ } @findings) ? 2
       : (grep { /^WARN/ } @findings) ? 1
       : 0;
exit $rc;
```
```yaml
---
# brocade_backup.yml
# Usage: ansible-playbook -i inventory brocade_backup.yml
# Inventory group: brocade_switches
# Required vars: backup_user, backup_server, backup_path

- name: Brocade Fabric OS — Configuration Backup
  hosts: brocade_switches
  gather_facts: false
  vars:
    backup_user: svcbackup
    backup_server: 10.0.0.5
    backup_path: /backups/brocade
    date_stamp: "{{ lookup('pipe', 'date +%Y%m%d_%H%M%S') }}"

  tasks:

    - name: Upload switch configuration via configupload (SCP)
      ansible.builtin.raw: >
        configupload -all -scp
        "{{ backup_server }},{{ backup_user }},{{ backup_path }}/{{ inventory_hostname }}_config_{{ date_stamp }}.txt"
      register: configupload_result
      # Success needs Broadcom's success message. Needs SSH key login to the backup server.
      # With Virtual Fabrics, also back up the separate file (configupload -vf).
      failed_when: >-
        configupload_result.rc != 0 or
        'configUpload complete' not in configupload_result.stdout

    - name: Capture firmware version
      ansible.builtin.raw: firmwareshow
      register: firmware_output

    - name: Save firmware output to local file
      ansible.builtin.copy:
        content: "{{ firmware_output.stdout }}"
        dest: "/tmp/{{ inventory_hostname }}_firmware_{{ date_stamp }}.txt"
      delegate_to: localhost

    - name: Capture switchshow output
      ansible.builtin.raw: switchshow
      register: switchshow_output

    - name: Save switchshow output to local file
      ansible.builtin.copy:
        content: "{{ switchshow_output.stdout }}"
        dest: "/tmp/{{ inventory_hostname }}_switchshow_{{ date_stamp }}.txt"
      delegate_to: localhost

    - name: Archive all outputs to backup server
      ansible.builtin.shell: |
        tar czf {{ backup_path }}/{{ inventory_hostname }}_backup_{{ date_stamp }}.tar.gz \
          /tmp/{{ inventory_hostname }}_firmware_{{ date_stamp }}.txt \
          /tmp/{{ inventory_hostname }}_switchshow_{{ date_stamp }}.txt
      delegate_to: localhost

    - name: Report backup completion
      ansible.builtin.debug:
        msg: "Backup complete for {{ inventory_hostname }} — archive: {{ backup_path }}/{{ inventory_hostname }}_backup_{{ date_stamp }}.tar.gz"
```
```bash
#!/bin/bash
# brocade_daily_check.sh — run the health check, and keep the result and error log
# Usage: SWITCH_HOST=<ip> SWITCH_USER=<user> REPORT_DIR=<folder> ./brocade_daily_check.sh
# Keep it in the same folder as brocade_fabric_health.sh.
# Exit codes: 0 = OK, 2 = problem found, 3 = UNKNOWN (could not check)
set -u

: "${SWITCH_HOST:?set SWITCH_HOST}" "${SWITCH_USER:?set SWITCH_USER}" "${REPORT_DIR:?set REPORT_DIR}"
DIR=$(cd "$(dirname "$0")" && pwd) || exit 3
REPORT="${REPORT_DIR}/${SWITCH_HOST}_$(date +%Y%m%d_%H%M%S).txt"
mkdir -p "$REPORT_DIR" && : > "$REPORT" || { echo "UNKNOWN: cannot write $REPORT" >&2; exit 3; }

bash "$DIR/brocade_fabric_health.sh" > "$REPORT" 2>&1
RC=$?
case $RC in 0|2) ;; *) RC=3;; esac

# Save the error log too. Review it by severity: not every entry is a fault.
if ! ssh -n -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=10 \
    "${SWITCH_USER}@${SWITCH_HOST}" "errdump" >> "$REPORT" 2>&1; then
  echo "UNKNOWN: could not read errdump" >> "$REPORT"
  [ "$RC" -eq 2 ] || RC=3
fi

cat "$REPORT"
echo "Saved: $REPORT"
exit "$RC"
```
```batch
@echo off
REM brocade-health.bat — requires plink.exe from PuTTY (https://www.putty.org)
REM FIRST-TIME: run plink.exe -ssh admin@<IP> and accept the fingerprint.

set SWITCH_HOST=192.168.1.10
set SSH_USER=admin
set PLINK=plink.exe

echo === Brocade Fabric Health Check ===
echo Switch: %SWITCH_HOST%

echo ----------------------------------------
echo SWITCH STATUS (switchshow)
echo ----------------------------------------
%PLINK% -ssh -l %SSH_USER% -batch %SWITCH_HOST% "switchshow"

echo ----------------------------------------
echo FABRIC TOPOLOGY (fabricshow)
echo ----------------------------------------
%PLINK% -ssh -l %SSH_USER% -batch %SWITCH_HOST% "fabricshow"

echo ----------------------------------------
echo ERROR LOG (errdump)
echo ----------------------------------------
%PLINK% -ssh -l %SSH_USER% -batch %SWITCH_HOST% "errdump"

echo ----------------------------------------
echo INSTALLED LICENSES (license --show)
echo ----------------------------------------
%PLINK% -ssh -l %SSH_USER% -batch %SWITCH_HOST% "license --show"

echo Done.
```
```powershell
# brocade-port-report.ps1
# Usage: .\brocade-port-report.ps1 -SwitchHost <IP> -SshUser <user> -PlinkPath <path>
# Requires: plink.exe from PuTTY. FIRST-TIME: run plink.exe -ssh admin@<IP> and accept fingerprint.

param(
    [Parameter(Mandatory)][string]$SwitchHost,
    [string]$SshUser   = "admin",
    [string]$PlinkPath = "plink.exe"
)

function Invoke-Plink {
    param([string]$Command)
    $output = & $PlinkPath -ssh -l $SshUser -batch $SwitchHost $Command 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: plink failed for command: $Command" -ForegroundColor Red
        exit 1
    }
    return $output
}

Write-Host "=== Brocade Port Status Report ===" -ForegroundColor Cyan
Write-Host "Switch : $SwitchHost"
Write-Host "Date   : $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"

$switchShowLines = Invoke-Plink "switchshow"
$portStatsLines  = Invoke-Plink "portstatsshow"

$ports = @()
foreach ($line in $switchShowLines) {
    if ($line -match '^\s*(\d+)\s+\d+\s+\S+\s+\S+\s+(\S+)\s+(Online|No_Light|Offline|Faulty|In_Sync|No_Module|Testing)\s+FC\s+(\S+)') {
        $ports += [PSCustomObject]@{ Port = $Matches[1]; Speed = $Matches[2]; State = $Matches[3]; Mode = $Matches[4] }
    }
}

$errorMap = @{}
$currentPort = $null
foreach ($line in $portStatsLines) {
    if ($line -match '^port\s+(\d+)') { $currentPort = $Matches[1] }
    elseif ($currentPort -and $line -match '^\s+(enc_in|loss_sync|link_fail)\s+(\d+)') {
        if (-not $errorMap.ContainsKey($currentPort)) { $errorMap[$currentPort] = @{ enc_in = 0; loss_sync = 0; link_fail = 0 } }
        $errorMap[$currentPort][$Matches[1]] = [int]$Matches[2]
    }
}

Write-Host ("{0,-6} {1,-8} {2,-12} {3,-10} {4,-8} {5,-8} {6}" -f "Port","Speed","State","Mode","EncErr","LossSync","LinkFail")
Write-Host ("-" * 65)

foreach ($p in $ports | Sort-Object { [int]$_.Port }) {
    $enc      = if ($errorMap[$p.Port]) { $errorMap[$p.Port]["enc_in"] } else { 0 }
    $lossSync = if ($errorMap[$p.Port]) { $errorMap[$p.Port]["loss_sync"] } else { 0 }
    $linkFail = if ($errorMap[$p.Port]) { $errorMap[$p.Port]["link_fail"] } else { 0 }
    $hasError = ($p.State -ne "Online") -or ($enc -gt 0) -or ($lossSync -gt 0) -or ($linkFail -gt 0)
    $color    = if ($hasError) { "Red" } else { "Green" }
    Write-Host ("{0,-6} {1,-8} {2,-12} {3,-10} {4,-8} {5,-8} {6}" -f $p.Port,$p.Speed,$p.State,$p.Mode,$enc,$lossSync,$linkFail) -ForegroundColor $color
}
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

- [Fabric Os — Procedures](procedures.md)
- [Fabric Os — CLI Reference](cli-reference.md)
- [Fabric Os — Health Checks](health-checks.md)
