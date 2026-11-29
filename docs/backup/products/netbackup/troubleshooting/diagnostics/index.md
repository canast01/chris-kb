---
tags:
  - netbackup
  - troubleshooting
search:
  boost: 1.5
description: "NetBackup diagnostic commands: query failed jobs with bpdbjobs, check storage unit capacity with bpstulist and nbdevquery, verify policy and client..."
---
# NetBackup — Diagnostics

<div class="kb-summary">
NetBackup diagnostic commands: query failed jobs with bpdbjobs, check storage unit capacity with bpstulist and nbdevquery, verify policy and client config, increase verbose logging with bpsetconfig, check catalog consistency, and generate the nbsu bundle for Cohesity support cases.

*Applies to: NetBackup 11.x on Linux primary/media servers (commands checked against the 11.2 Commands Reference Guide)*
</div>

```d2
direction: right

B: "B" {shape: rectangle}
C: "bpdbjobs -report -jobid id\nRead exit code and error text" {shape: rectangle}
D: "bpstulist -U\nnbdevquery -listdp -stype PureDisk" {shape: rectangle}
E: "Check policy client list\nbppllist policyname -L" {shape: rectangle}
F: "bpdbm -consistency 0\nCheck catalog database on primary" {shape: rectangle}
G: "bplist -C client -t 0 -l\nVerify image exists and not expired" {shape: rectangle}
H: "H" {shape: rectangle}
I: "ping media-server\nnetstat -an | grep 1556" {shape: rectangle}
J: "Check media server status\nnbemmcmd -listhosts -verbose" {shape: rectangle}
K: "Check bpcd on client\nTest client-server connectivity" {shape: rectangle}
L: "vxlogview -o 117 -t 24:00:00\nCheck nbjm log for detail" {shape: rectangle}
M: "Check MSDP usage\ncrcontrol --dsstat" {shape: rectangle}
N: "bpplsched policyname -L\nVerify schedule and backup window" {shape: rectangle}
O: "Check master disk and PostgreSQL\ndu -sh /usr/openv/netbackup/db" {shape: rectangle}
P: "Adjust retention or rerun\nbpexpdate to extend if needed" {shape: rectangle}
Q: "Collect nbsu bundle\nfor Cohesity support case" {shape: rectangle}
A: "NetBackup Issue" {shape: rectangle}

B -> C
B -> D
B -> E
B -> F
B -> G
H -> I
H -> J
H -> K
H -> L
D -> M
E -> N
F -> O
G -> P
I -> Q
J -> Q
K -> Q
L -> Q
M -> Q
N -> Q
O -> Q
P -> Q
```

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
step_1_check_failed_jobs: "Step 1 — Check failed jobs" {shape: rectangle}
step_2_check_storage_unit_and_pool_c: "Step 2 — Check storage unit and pool capacity" {shape: rectangle}
step_3_check_policy_and_client_confi: "Step 3 — Check policy and client configuration" {shape: rectangle}
step_4_check_media_server_status_and: "Step 4 — Check media server status and catalog" {shape: rectangle}
step_5_read_vxul_logs: "Step 5 — Read VxUL logs" {shape: rectangle}
step_6_increase_verbose_logging_temp: "Step 6 — Increase verbose logging temporarily" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> step_1_check_failed_jobs: investigate
symptom -> step_2_check_storage_unit_and_pool_c: investigate
symptom -> step_3_check_policy_and_client_confi: investigate
symptom -> step_4_check_media_server_status_and: investigate
symptom -> step_5_read_vxul_logs: investigate
symptom -> step_6_increase_verbose_logging_temp: investigate
step_1_check_failed_jobs -> resolution
step_2_check_storage_unit_and_pool_c -> resolution
step_3_check_policy_and_client_confi -> resolution
step_4_check_media_server_status_and -> resolution
step_5_read_vxul_logs -> resolution
step_6_increase_verbose_logging_temp -> resolution
```

## Before you begin

- **Access:** NetBackup admin role on the master server; root or sudo on Linux master/media servers
- **Gather first:** the failed job ID (from Admin Console or `bpdbjobs`), the exit code, the policy name, and the affected client hostname
- **Scope:** confirm whether the failure affects one client, one policy, one media server, or all backups
- **Exit codes:** NetBackup exit codes are specific — always look up the exact code with `bperror -S <code> -r` or the NetBackup Status Codes Reference Guide before drawing conclusions

---

## Step 1 — Check failed jobs

```bash
# Backup status report for the last 24 hours (non-zero status = failure or partial)
/usr/openv/netbackup/bin/admincmd/bperror -backstat -hoursago 24 -U

# Get the full record for a specific job
/usr/openv/netbackup/bin/admincmd/bpdbjobs -report -jobid <job-id> -all_columns

# Look up a status code: message, explanation and recommended action
/usr/openv/netbackup/bin/admincmd/bperror -S <status-code> -r

# Common status codes (NetBackup Status Codes Reference Guide):
# 0    = the requested operation was successfully completed
# 1    = the requested operation was partially successful
# 13   = file read failed
# 58   = can't connect to client
# 96   = unable to allocate new media for backup, storage unit has none available
# 196  = client backup was not attempted because backup window closed
# 213  = no storage units available for use

# Jobs database report (includes state of active and queued jobs)
/usr/openv/netbackup/bin/admincmd/bpdbjobs -report
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14661397-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14660746-172138819 and https://docs.cohesity.com/docs/netbackup/11.2.0.1/44037985-173488551-0/v15099768-173488551
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpdbjobs: command not found` | Verify NetBackup is installed and add `/usr/openv/netbackup/bin/admincmd` to your PATH or use the full path. |
    | `Error: Cannot connect to database` | Check that bpdbm is up with `/usr/openv/netbackup/bin/bpdbm -alive` and check connectivity to the primary server. |
    | `Error: Invalid job ID <job-id>` | Use `bpdbjobs -report` without filters first to list valid job IDs, then substitute the actual numeric ID. |
---

## Step 2 — Check storage unit and pool capacity

```bash
# List all storage units in full format
/usr/openv/netbackup/bin/admincmd/bpstulist -U

# Check MSDP disk pool capacity and usage
/usr/openv/netbackup/bin/admincmd/nbdevquery -listdp -stype PureDisk -U

# MSDP storage usage (run on the MSDP storage server)
/usr/openv/pdde/pdcr/bin/crcontrol --dsstat

# List tape media in a volume pool
/usr/openv/volmgr/bin/vmquery -b -pn <volume-pool-name>

# Check tape drive and robot configuration
/usr/openv/volmgr/bin/tpconfig -d
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14667404-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14669537-172138819 and https://docs.cohesity.com/docs/netbackup/11.0/25074086-168257404-0/v33187953-168257404 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14674451-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14672070-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpstulist: command not found` | Verify NetBackup is installed and `/usr/openv/netbackup/bin/admincmd/` is in PATH or use the full path. |
    | `crcontrol` cannot reach the deduplication engine | Run it on the MSDP storage server and confirm the MSDP storage path is mounted. |
    | `vmquery`: pool not found | Replace `<volume-pool-name>` with an actual volume pool name (list pools with `vmpool -listall`). |
---

## Step 3 — Check policy and client configuration

```bash
# List all policies with schedule and client detail
/usr/openv/netbackup/bin/admincmd/bppllist -allpolicies -L

# List the schedules of a policy (backup windows, frequency, type)
/usr/openv/netbackup/bin/admincmd/bpplsched <policy-name> -L

# List backed-up files for a client
/usr/openv/netbackup/bin/bplist -C <client-hostname> -t 0 -l -R /
# -t 0 = Standard policy type (13 = MS-Windows); -l = long listing

# List the clients in a policy
/usr/openv/netbackup/bin/admincmd/bpplclients <policy-name> -L

# Show one policy in long format (attributes, clients, schedules)
/usr/openv/netbackup/bin/admincmd/bppllist <policy-name> -L
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14665087-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14665154-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14663383-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14664482-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bppllist: policy 'prod-daily-backup' not found` | Verify the policy name spelling and that it exists in the NetBackup master server configuration. |
    | `bplist` returns no files for the client | Confirm the client name matches the policy client name and that the `-t` policy type is correct; add the client to a policy with `bpplclients <policy> -add`. |
    | `Error: NetBackup master server is not running` | Start the NetBackup services on the primary server and confirm them with `bpps -x`. |
---

## Step 4 — Check media server status and catalog

```bash
# List all hosts registered in EMM
/usr/openv/netbackup/bin/admincmd/nbemmcmd -listhosts -verbose

# List the NetBackup servers (primary and media) known to EMM
/usr/openv/netbackup/bin/admincmd/nbemmcmd -listhosts -nbservers

# Update a media server's EMM record (machine type media)
/usr/openv/netbackup/bin/admincmd/nbemmcmd -updatehost -machinename <media-server> -machinetype media

# Check catalog consistency
/usr/openv/netbackup/bin/bpdbm -consistency 0

# Check catalog disk usage
du -sh /usr/openv/netbackup/db/

# Test network connectivity to media server
ping -c 10 <media-server>
traceroute <media-server>

# Verify PBX port 1556 is listening on primary and media servers
ss -tlnp | grep 1556
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14669671-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14660975-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `nbemmcmd: command not found` | Verify NetBackup is installed and add `/usr/openv/netbackup/bin/admincmd` to PATH, or use the full path to the binary. |
    | `Host <media-server> is not registered in EMM` | Add it with `nbemmcmd -addhost -machinename <media-server> -machinetype media -masterserver <primary-server>`. |
---

## Step 5 — Read VxUL logs

```bash
# Unified logging (VxUL) log location
ls /usr/openv/logs/

# Query unified logs by originator ID (OID) for the last 24 hours
# OID 116 = nbpem (policy execution manager)
vxlogview -o 116 -t 24:00:00 | less

# OID 117 = nbjm (job manager)
vxlogview -o 117 -t 24:00:00 | less

# OID 118 = nbrb (resource broker)
vxlogview -o 118 -t 24:00:00 | less

# OID 226 = nbstserv (storage lifecycle services)
vxlogview -o 226 -t 24:00:00 | less

# Legacy log directories (create them to enable legacy debug logging)
mkdir -p /usr/openv/netbackup/logs/bpcd     # client daemon
mkdir -p /usr/openv/netbackup/logs/bpbrm    # backup/restore manager
mkdir -p /usr/openv/netbackup/logs/bprd     # request daemon
mkdir -p /usr/openv/netbackup/logs/bpdm     # disk manager
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14675155-172138819 and https://docs.cohesity.com/docs/netbackup/11.2.0.1/86063237-173772185-0/v40600850-173772185 and https://docs.cohesity.com/docs/netbackup/11.2.0.1/86063237-173772185-0/v40601235-173772185
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `vxlogview: command not found` | Use the full path `/usr/openv/netbackup/bin/vxlogview`. |
    | `Permission denied` | Run the vxlogview and mkdir commands with `sudo` or as root user. |
    | `No such file or directory: /usr/openv/logs/` | Confirm NetBackup is installed in the default location (`/usr/openv`). |
---

## Step 6 — Increase verbose logging temporarily

```bash
# Set verbose level to 3 (moderate) on master server
/usr/openv/netbackup/bin/admincmd/bpsetconfig -h <master-server> <<'EOF'
VERBOSE = 3
EOF
# Higher values write more detail and large logs; use briefly

# After reproducing the issue, revert to default
/usr/openv/netbackup/bin/admincmd/bpsetconfig -h <master-server> <<'EOF'
VERBOSE = 0
EOF

# Set on a specific media server
/usr/openv/netbackup/bin/admincmd/bpsetconfig -h <media-server> <<'EOF'
VERBOSE = 3
EOF
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14666895-172138819 and https://docs.cohesity.com/docs/netbackup/11.2.0.1/86063237-173772185-0/v40601415-173772185
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpsetconfig: invalid host <master-server>` | Replace `<master-server>` with the actual FQDN or IP address of your NetBackup master server (e.g., `nbmaster.corp.local`). |
    | `bpsetconfig: permission denied` | Run the command as root or with sudo, as NetBackup configuration changes require elevated privileges. |
    | `bpsetconfig: connection timeout to <media-server>` | Verify the media server is reachable and the NetBackup daemons are running with `bpps -a` on the target host. |
---

## Step 7 — Generate nbsu bundle for a Cohesity support case

```bash
# Generate the NetBackup Support Utility bundle on the primary server
/usr/openv/netbackup/bin/support/nbsu
# Output: NBSU_<hostname>_<role>_<mmddyyyy>_<timestamp>.tgz in the nbsu directory
# (use -altdir <path> to write it elsewhere)

# Include job detail for the failing job in the case
/usr/openv/netbackup/bin/admincmd/bpdbjobs -report -jobid <job-id> -all_columns \
  > /tmp/job_<job-id>_report.txt

# Include storage unit status
/usr/openv/netbackup/bin/admincmd/bpstulist -U > /tmp/stu_status.txt
/usr/openv/netbackup/bin/admincmd/nbdevquery -listdp -stype PureDisk -U >> /tmp/stu_status.txt

# Upload to the Cohesity support case with:
# - the NBSU .tgz file
# - Job ID, exit code, and time window of the issue
# - Policy name, client name, and storage unit name
```


```text title="Expected output"
Output varies by environment; see https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v48052827-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14660746-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14667404-172138819 and https://docs.cohesity.com/docs/netbackup/11.2/15263389-172138819-0/v14669537-172138819
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bpdbjobs: Job ID <job-id> not found` | Replace `<job-id>` with the actual numeric job ID from the failed backup job. |
    | `nbsu: Permission denied` | Run nbsu as root (or Administrator on Windows). |
    | `bpstulist: command not found` | Ensure you are running these commands on the NetBackup master server and the PATH includes `/usr/openv/netbackup/bin/admincmd/`. |
---

## Log locations

| Source | Path / Command | What to look for |
|---|---|---|
| VxUL (nbpem / nbjm) | `vxlogview -o 116 -t 24:00:00` / `vxlogview -o 117 -t 24:00:00` | Policy scheduling and job manager errors |
| Legacy logs | `/usr/openv/netbackup/logs/<daemon>/` | Pre-VxUL daemon logs |
| Catalog | `/usr/openv/netbackup/db/` (PostgreSQL) | Catalog inconsistency and size issues |
| bpdbjobs job report | `bpdbjobs -report -jobid <id> -all_columns` | Full job record with exit code |
| MSDP usage | `/usr/openv/pdde/pdcr/bin/crcontrol --dsstat` | MSDP storage usage |
| Windows Event Log | Get-EventLog Application source NetBackup | Windows NBU errors |

---

## See also

- [NetBackup — Common Issues](../common-issues/)
- [NetBackup — Escalation](../escalation/)
- [NetBackup — Health Checks](../../operations/health-checks/)

## Verify resolution

- `bperror -backstat -hoursago 24 -U` shows no new failures for the affected policy/client
- `nbdevquery -listdp -U` shows the affected disk pools below their high water mark
- Trigger a manual backup of the affected policy: confirm it completes with exit code 0
- `vxlogview -o 117 -t 01:00:00` shows no new job manager errors in the last hour
