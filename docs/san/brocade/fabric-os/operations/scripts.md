---
tags:
  - operations
  - san
description: "Scripts for Brocade switches that only read: health, links, zoning check, a daily report, a report from Windows, and a backup with Ansible."
---
# Brocade Fabric OS — Scripts

<div class="kb-summary">
Small scripts that only read, and a backup with Ansible.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

| Script | What it does | Runs on |
|---|---|---|
| [Health](#health-check) | Switch, port faults, links, counters | Linux, macOS |
| [Daily report](#daily-report) | Runs the health check, and saves it | Linux, macOS |
| [Links](#traffic-on-the-links) | Links and their traffic now | Python |
| [Zoning](#zoning-check) | Finds broken and mixed zones | Perl |
| [Windows](#report-from-windows) | Saves the output of six commands | PowerShell |
| [Backup](#backup-with-ansible) | Saves the settings of all switches | Ansible |

They were checked for syntax, but **not run against a real switch**. Try each one on a test switch first.

## Before you begin

- A login on the switch that can **only read**. The backup needs chassis rights
- [SSH keys](../security/authentication.md#ssh-keys). No script asks for a password
- The host key of each switch in `known_hosts`. Connect once by hand, and **compare the fingerprint** with the one from `sshutil showhostkey`

**Exit code 3 means "couldn't check".** Treat it as a problem, and never as OK.

## Health Check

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

## Daily Report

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

## Traffic on the Links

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

## Zoning Check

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

## Report from Windows

```powershell
# brocade-report.ps1 — save what a switch shows, from Windows. It only reads.
# Usage: .\brocade-report.ps1 -Switch <name or IP> -User <user>
# Uses the ssh that comes with Windows. Needs SSH key login, and a known host key.
param(
    [Parameter(Mandatory)][string]$Switch,
    [Parameter(Mandatory)][string]$User,
    [string]$Folder = ".\brocade-reports"
)

New-Item -ItemType Directory -Force -Path $Folder | Out-Null
$file   = Join-Path $Folder "$($Switch)_$(Get-Date -Format 'yyyyMMdd_HHmmss').txt"
$failed = $false

foreach ($command in 'switchshow', 'fabricshow', 'islshow', 'porterrshow', 'mapsdb --show', 'errdump') {
    $out = ssh -n -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=10 "$User@$Switch" $command 2>&1
    if ($LASTEXITCODE -ne 0 -or -not $out) {
        Write-Warning "UNKNOWN: no answer to '$command'"
        $failed = $true
    }
    "=== $command ===", $out, '' | Out-File -FilePath $file -Append -Encoding utf8
}

Write-Host "Saved: $file"
if ($failed) { exit 3 }
```

## Backup with Ansible

```yaml
---
# brocade_backup.yml — save the settings of every switch
# Usage: ansible-playbook -i inventory brocade_backup.yml
# Inventory group: brocade_switches. The switches need SSH key login to the backup server.

- name: Brocade Fabric OS - configuration backup
  hosts: brocade_switches
  gather_facts: false
  vars:
    backup_user: svcbackup
    backup_server: 10.0.0.5
    backup_path: /backups/brocade      # must exist on the backup server
    local_path: ./brocade-reports      # on the computer that runs Ansible

  tasks:
    - name: Fix one time stamp, so that all files of this run match
      ansible.builtin.set_fact:
        stamp: "{{ now(fmt='%Y%m%d_%H%M%S') }}"

    - name: Send the settings to the backup server
      ansible.builtin.raw: >-
        configupload -all -scp
        "{{ backup_server }},{{ backup_user }},{{ backup_path }}/{{ inventory_hostname }}_{{ stamp }}.txt"
      register: upload
      changed_when: false
      # Only Broadcom's own success message counts
      failed_when: >-
        upload.rc != 0 or 'configUpload complete' not in upload.stdout

    - name: Read version and ports
      ansible.builtin.raw: "{{ item }}"
      loop: [firmwareshow, switchshow]
      register: reports
      changed_when: false

    - name: Make the local folder
      ansible.builtin.file:
        path: "{{ local_path }}"
        state: directory
        mode: "0700"
      delegate_to: localhost
      run_once: true

    - name: Keep both reports next to each other
      ansible.builtin.copy:
        content: "{{ item.stdout }}"
        dest: "{{ local_path }}/{{ inventory_hostname }}_{{ item.item }}_{{ stamp }}.txt"
        mode: "0600"
      loop: "{{ reports.results }}"
      loop_control:
        label: "{{ item.item }}"
      delegate_to: localhost
```

With Virtual Fabrics, you also need the second file. See [Make a Backup](backup-restore.md#make-a-backup).

## Verify

- Stop one script halfway, or use a wrong name: it must say `UNKNOWN`, and not OK
- Compare the first report with what you see on the switch
- Open one backup file on the server

## See also

- [Health Checks](health-checks.md)
- [Backup and Restore](backup-restore.md)
- [Authentication](../security/authentication.md)
