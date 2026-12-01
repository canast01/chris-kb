---
tags:
  - netbackup
  - troubleshooting
search:
  boost: 1.5
description: "NetBackup support escalation: how to collect the nbsu log bundle, open a Cohesity support case, set severity, and follow the escalation path for unresolved..."
---
# NetBackup — Escalation

<div class="kb-summary">
NetBackup support escalation: how to collect the nbsu log bundle, open a Cohesity support case, set severity, and follow the escalation path for unresolved backup failures, catalog issues, and media errors.

*Applies to: NetBackup 11.x (commands checked against the 11.2 Commands Reference Guide)*
</div>

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "On-Call Engineer" as ENG
participant "NetBackup\nSystem" as SYS
participant "Vendor Support" as SUP

ENG -> SYS: Severity Levels
SYS --> ENG: Output
ENG -> SYS: Pre-Escalation Triage Checklist
SYS --> ENG: Output
ENG -> SYS: Step-by-Step Data Collection
SYS --> ENG: Output
ENG -> SUP: Escalate with diagnostic bundle
SUP --> ENG: Case / resolution path

@enduml
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- **Access:** NetBackup admin account on the master server; root/Administrator on master and affected media servers
- **Gather first:** exact error code from the failed job (bpdbjobs output), affected policy name, and storage unit
- **Scope:** confirm whether the issue affects a single client, a single policy, all jobs, or all media servers
- **Do not retry:** if a catalog backup has failed, do not attempt another until you understand why — a broken catalog can compound into total data loss
- **Logging:** increase log verbosity to 5 for the relevant process before reproducing (`bp.conf: VERBOSE = 5`)

---

## Severity Levels

| Severity | Definition | Response SLA |
|---|---|---|
| S1 — Critical | Master server down; catalog corrupted; production data loss risk; no workaround | Per your Cohesity support contract |
| S2 — High | All backup jobs failing; MSDP pool full blocking backups; key policy group missing window | Per your Cohesity support contract |
| S3 — Medium | Single policy failing; intermittent job errors; dedup ratio degraded | Per your Cohesity support contract |
| S4 — Low | Performance tuning question; documentation request; non-critical feature behaviour | Per your Cohesity support contract |

## Pre-Escalation Triage Checklist

| Check | Command | Expected |
|---|---|---|
| NetBackup master service running | `bpps -x` (Linux) / `bpps.exe -x` (Windows) | `bprd`, `bpdbm`, `bpjobd` listed as running |
| Disk pool space adequate | `nbdevquery -listdv -stype PureDisk -U` | Storage unit shows < 80% full |
| Catalog backup current | `bpimagelist -hoursago 24 -policy <catalog-policy> -U` | Successful catalog backup within last 24 hours |
| Media server names resolve | `bpclntcmd -hn <media-server>` | Returns the host name and IP address without error |
| Tape robot responding (if applicable) | `tpconfig -d` | Robot inventory returns without `TapeAlert` errors |
| Policy and schedule active | `bppllist <policy-name> -L` | Policy shows `Active` status |
| Catalog consistency | `bpdbm -consistency 0` | No inconsistencies reported |

---

## Step-by-Step Data Collection

Run all the following on the master server as root/Administrator before opening the SR.

### 1. Get NetBackup version

```bash
# Version, platform and install path of a host (run on the primary server)
bpgetconfig -g <hostname> -L
```

```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14661899-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpgetconfig: command not found` | Use the full path `/usr/openv/netbackup/bin/admincmd/bpgetconfig`. |
### 2. Collect failing job details

```bash
# Backup status report for the last 48 hours
bperror -backstat -hoursago 48 -U
# Full record for a specific job ID
bpdbjobs -report -jobid <jobid> -most_columns
# Error log entries for the job
bperror -jobid <jobid> -U
# Get policy and storage unit configuration
bppllist <policy-name> -L > /tmp/policy-config.txt
bpstulist -label <stu-name> -U > /tmp/stu-config.txt
```

```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14661397-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14660746-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14665087-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14667404-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpdbjobs: command not found` | Run it on a NetBackup server with the full path `/usr/openv/netbackup/bin/admincmd/bpdbjobs`. |
    | `bppllist: policy <policy-name> does not exist` | Verify the policy name is correct by running `bppllist` to list all available policies, then use the exact policy name from the output. |
### 3. Run the nbsu support utility

```bash
# Run nbsu on the primary server — the primary artifact for Cohesity support
# Writes NBSU_<hostname>_<role>_<mmddyyyy>_<timestamp>.tgz to the nbsu directory
/usr/openv/netbackup/bin/support/nbsu
# Confirm bundle location
ls -lh /usr/openv/netbackup/bin/support/NBSU_*.tgz
# On Windows (output is a .cab file in the same directory)
"<install_path>\NetBackup\bin\support\nbsu.exe"
```

```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v48052827-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `/usr/openv/netbackup/bin/support/nbsu: Permission denied` | Run the command with sudo or as root user. |
    | nbsu cannot write its output | Free space in the nbsu directory, or write the bundle elsewhere with `nbsu -altdir <path>`. |
    | NetBackup services not running | Start the NetBackup services and confirm them with `bpps -x` before running nbsu. |
### 4. Collect key log files manually (if nbsu fails)

```bash
# Most recent bpbrm legacy debug log (file names: <user>.<mmddyy>_<nnnnn>.log)
ls -t /usr/openv/netbackup/logs/bpbrm/ | head -1
# Catalog consistency
bpdbm -consistency 0 > /tmp/catalog-check.txt 2>&1
# Device and robot configuration
tpconfig -d > /tmp/tpconfig.txt 2>&1
vmquery -a 2>&1 | head -50 > /tmp/media-status.txt
```

```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2.0.1/86063237-173772185-0/v40601393-173772185 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14660975-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14672070-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14674451-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ls: cannot access '/usr/openv/netbackup/logs/bpbrm/'` | The legacy log directory does not exist; create it (`mklogdir` or `mkdir`) and reproduce the problem. |
    | `bpdbm: command not found` | Run it on the primary server with the full path `/usr/openv/netbackup/bin/bpdbm`. |
    | `vmquery: command not found` | Use the full path `/usr/openv/volmgr/bin/vmquery`. |
### 5. Write the timeline

```text
NetBackup version: 11.2.0.1
Master server: nbu-master.example.com (Linux RHEL 8.6)
Media servers: nbu-media-01.example.com, nbu-media-02.example.com
Storage: MSDP pool on PowerStore 1000T, 50 TB allocated

Issue first observed: 2026-06-15 02:00 UTC (scheduled backup window)
Last known good backup: 2026-06-14 02:30 UTC

Error observed:
  Job ID 45231 — Policy: PROD_DB — Status: 58 (can't connect to client)
  Job ID 45232 — Policy: PROD_FS — Status: 96 (unable to allocate new media)

Steps already taken:
  - Verified network connectivity to affected clients
  - Checked media server is reachable
  - Did NOT restart nbwmc or bprd

Blast radius:
  - All backup jobs for PROD_DB policy failing
  - Other policies appear unaffected
```

---

## How to Open a Cohesity Support Case

NetBackup is now a Cohesity product; open cases through the Cohesity support portal at [support.cohesity.com](https://support.cohesity.com).

1. Sign in to the support portal with your Cohesity support account.
2. Open a new case for **NetBackup**.
3. Enter the exact version string (from `bpgetconfig -g <primary-server> -L`).
4. Set the severity:
   - **S1**: Primary server down; catalog inaccessible; data loss risk; production backup completely halted
   - **S2**: Major backup jobs failing; backup window being missed; workaround not available
   - **S3**: Single policy failing; performance degraded; workaround available
   - **S4**: Configuration question, feature request, documentation
5. In the **Summary** field: `NetBackup 11.2.0.1 — All PROD_DB backup jobs failing with status 58 since 2026-06-15 02:00 UTC`.
6. In the **Description**, paste:
   - Version and OS
   - Policy name, storage unit type, and client OS
   - Job IDs and exact status codes
   - Timeline (from step 5 above)
   - What you have already tried
7. Upload attachments:
   - `NBSU_<host>_<role>_<date>_<time>.tgz` — the nbsu support bundle
   - `bpdbjobs` report output
   - Any manual log files collected
8. Submit the case and record the case number.

---

## Escalation Path

![NetBackup — Escalation — Diagram](../../../../../assets/backup-netbackup-troubleshooting-escalation-diagram.svg)

---

## What NOT to Do

| Do NOT do this | Why | What to do instead |
|---|---|---|
| Restart `nbwmc` or `bprd` mid-investigation | Clears in-memory job state; support loses visibility into what the daemons were doing | Wait for Cohesity support guidance on when it is safe to restart daemons |
| Run `bpimport` or `bpexpdate` to "clean up" failed jobs before opening a case | Modifies catalog state permanently; removes data support needs to diagnose | Open the case first; run cleanup only after SR guidance |
| Delete expired images manually from the MSDP pool | Can corrupt the dedup fingerprint database | Use `nbdelete` with Cohesity support guidance; never remove files from the MSDP disk directory |
| Increase `VERBOSE` to 5 globally in `bp.conf` and leave it permanently | Generates gigabytes of logs per hour; can fill disk and crash the master server | Enable verbose logging for the specific process and time window; revert after capturing |
| Restore from an unchecked backup image without `bpverify` | A corrupted image will appear to restore successfully but produce garbled data | Run `bpverify -backupid <backup-id>` to confirm image integrity before relying on it for recovery |

---

## Useful Commands for Case Updates

```bash
# Current daemon status — check for secrets first, then use the secure upload
bpps -x 2>&1
# Backup status report for the last 24 hours
bperror -backstat -hoursago 24 -U
# Catalog size and consistency
bpdbm -consistency 0 2>&1
du -sh /usr/openv/netbackup/db/
# MSDP disk volume state and capacity
nbdevquery -listdv -stype PureDisk -U
# Media server name resolution (for each media server)
bpclntcmd -hn <media-server>
# bpcd processes on this host
bpps -a | grep bpcd
# Backup status for the last 6 hours, grouped by status code
bperror -backstat -by_statcode -hoursago 6 -U
```

```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14665732-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14661397-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14660975-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14669537-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14660333-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpps: command not found` | Verify NetBackup is installed and /usr/openv/netbackup/bin is in PATH, or use full path /usr/openv/netbackup/bin/bpps. |
    | `bpdbjobs: Database connection failed` | Check that bpdbm is up with `bpdbm -alive` and that the catalog file system has free space. |
    | `nbdevquery: No devices found matching filter` | Confirm MSDP pool name is correct and PureDisk devices are configured in NetBackup Admin Console under Storage > Disk Pools. |
---

## See also

- [NetBackup — Diagnostics](../diagnostics/)
- [NetBackup — Common Issues](../common-issues/)

---

## Verify resolution

- Confirm the failing policy runs successfully with `bpdbjobs -report` showing status 0
- Run `bpimagelist -hoursago 24 -policy <catalog-policy> -U` to verify a catalog backup completed after the fix
- Check that MSDP pool utilisation is within expected bounds (`nbdevquery -listdv -stype PureDisk -U`)
- Monitor backup windows for 2 full cycles (typically 48 hours) before closing the SR
