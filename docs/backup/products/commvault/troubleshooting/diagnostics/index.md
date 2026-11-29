---
tags:
  - commvault
  - troubleshooting
search:
  boost: 1.5
description: "Commvault diagnostic commands: identify job failures with qlist, test client readiness with qoperation checkready, verify DDB health, read CommServe and MediaAgent..."
---
# Commvault — Diagnostics

<div class="kb-summary">
Commvault diagnostic commands: identify job failures with qlist, test client readiness with qoperation checkready, verify DDB health, read CommServe and MediaAgent logs, and collect logs with Send Log Files for Commvault support cases.

*Applies to: Commvault 11.44 LTS / 11.46 Innovation / Commvault Cloud*
</div>

```d2
direction: right

A: "Job Failure Alert" {shape: rectangle}
B: "qlist job -j <id> -co r\nGet failure reason" {shape: rectangle}
C: "C" {shape: rectangle}
D: "qoperation checkready -c\nTest client readiness" {shape: rectangle}
E: "Deduplication Engines view\nCheck DDB health + space" {shape: rectangle}
F: "Check client credentials\nSubclient properties" {shape: rectangle}
G: "Send Log Files\nCollect logs for support" {shape: rectangle}
H: "H" {shape: rectangle}
I: "Check firewall TCP 8400/8403\nCheck GxFWD service on client" {shape: rectangle}
J: "Read clBackup.log\nOn client machine" {shape: rectangle}
K: "K" {shape: rectangle}
L: "Run Data Verification\non the DDB" {shape: rectangle}
M: "Check MA disk space\ndf -h or Get-PSDrive" {shape: rectangle}
N: "Open Commvault case\nsupport.commvault.com" {shape: rectangle}

A -> B
C -> D
C -> E
C -> F
C -> G
H -> I
H -> J
K -> L
K -> M
F -> G
I -> G
J -> G
L -> G
M -> G
G -> N
```

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
step_1_identify_the_failing_job: "Step 1 — Identify the failing job" {shape: rectangle}
step_2_test_connectivity_to_affected: "Step 2 — Test connectivity to affected clients" {shape: rectangle}
step_3_check_mediaagent_and_ddb_heal: "Step 3 — Check MediaAgent and DDB health" {shape: rectangle}
step_4_read_log_files: "Step 4 — Read log files" {shape: rectangle}
step_5_collect_cvdiag_support_bundle: "Step 5 — Collect logs with Send Log Files" {shape: rectangle}
log_locations: "Log locations" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> step_1_identify_the_failing_job: investigate
symptom -> step_2_test_connectivity_to_affected: investigate
symptom -> step_3_check_mediaagent_and_ddb_heal: investigate
symptom -> step_4_read_log_files: investigate
symptom -> step_5_collect_cvdiag_support_bundle: investigate
symptom -> log_locations: investigate
step_1_identify_the_failing_job -> resolution
step_2_test_connectivity_to_affected -> resolution
step_3_check_mediaagent_and_ddb_heal -> resolution
step_4_read_log_files -> resolution
step_5_collect_cvdiag_support_bundle -> resolution
log_locations -> resolution
```

## Before you begin

- **Access:** CommServe admin credentials (Command Center or Java Console); SSH or RDP to CommServe, MediaAgent, and affected client systems
- **Gather first:** the Job ID (from Job Controller or email alert), the error code (4–5 digit number), and the affected client and subclient name
- **Scope:** confirm whether the failure affects a single client/subclient, all clients on one MediaAgent, or all jobs on the CommServe
- **Error codes:** search the Commvault Knowledge Base (`kb.commvault.com`) and Community (`community.commvault.com`) with the error code before opening a case, as the [Global Customer Support Guide](https://support.commvault.com/AdditionalInfo/GlobalTechnicalSupportGuide) recommends
- **Logging:** when a log reaches 5 MB it is renamed `<filename>_<timestamp>.log` and a new log is started; some logs keep several old versions, so check both current and rolled-over logs for the failure window ([Default Maximum Number for Log File Versions](https://documentation.commvault.com/11.46/commcell-console/default_maximum_number_for_log_file_versions.html))

---

## Step 1 — Identify the failing job

```bash
# On the CommServe host, after qlogin, from <software_installation_directory>/Base
# Typical Windows path: C:\Program Files\Commvault\ContentStore\Base

# Show one job by Job ID (any status: Completed, Failed, Killed, ...)
qlist job -j <job-id>

# Show only the failure/pending reason column for that job
qlist job -j <job-id> -co r

# List active jobs that are running
qlist job -js Running

# Backup job history of one subclient, failed jobs only
qlist jobhistory -c <client> -a <agent_type> -b <backupset> -s <subclient> -js Failed
```

```text title="Expected output (vendor documentation example for qlist jobhistory)"
JOBID STATUS     Subclient   STORAGEPOLICY
----- ---------  ---------   -------------
160   Completed  subclient1  SP_12
161   Completed  subclient1  SP_12
```

!!! note "Verified syntax"
    `qlist job` lists only active jobs unless `-j` is given; column codes for `-co` are
    `i o s p r d c` ([qlist job](https://documentation.commvault.com/11.46/commcell-console/qlist_job.html),
    [qlist jobhistory](https://documentation.commvault.com/11.46/commcell-console/qlist_jobhistory.html)).
    Errors print as `"job: Error errorcode : errordescription"`.

---

## Step 2 — Test connectivity to affected clients

Commvault uses TCP 8400 (CVD) and the tunnel port 8403 (CVD port + 3) by default
([TCP Ports Used for Services](https://documentation.commvault.com/11.44/commcell-console/tcp_ports_used_for_services.html)).

```bash
# From the CommServe: check readiness of a client (detailed HTML report)
qoperation checkready -c <client-name> -dt > checkready_detail.html

# On a UNIX client: test a connection through the firewall
# (port defaults to 8400 if omitted)
cd <software_installation_path>/Base
./cvfwc_ping <remote_client_name> <remote_host> 8400

# List all registered clients (name, OS, active state)
qlist client
```

```text title="Expected output (vendor documentation examples)"
cvfwc_ping, on success (return code 0):
Successfully connected

qlist client:
 NAME          OS                   ACTIVE
 ----          --                   ------
 spock         Windows Server 2003  Yes
 copper-Irina  Windows Server 2003  No
```

Sources: [qoperation checkready](https://documentation.commvault.com/11.46/commcell-console/qoperation_checkready.html),
[Testing Firewall Connectivity on a UNIX Client](https://documentation.commvault.com/11.46/commcell-console/testing_firewall_connectivity_on_unix_client.html),
[qlist client](https://documentation.commvault.com/11.46/commcell-console/qlist_client.html).

**If the readiness check fails:**
1. Confirm TCP 8400 and the tunnel port 8403 are open between CommServe and client (use telnet or Test-NetConnection)
2. On the client, verify the Commvault services, including the Commvault Network Daemon (GxFWD, `cvfwd`), are running
   - Windows: **Commvault > Process Manager** > Services tab
   - Linux/UNIX: `commvault -all list`
3. Check the client firewall (Windows Firewall or iptables) for ports 8400 and 8403

---

## Step 3 — Check MediaAgent and DDB health

```bash
# List all MediaAgents configured in the CommCell
qlist mediaagent

# Check disk space on the MediaAgent (run on the MA host)
# Windows:
Get-PSDrive -PSProvider FileSystem | Select-Object Name,
  @{n='UsedGB';e={[math]::Round($_.Used/1GB,1)}},
  @{n='FreeGB';e={[math]::Round($_.Free/1GB,1)}} | Format-Table

# Linux MediaAgent (use your DDB and mount-path volumes):
df -h <ddb_or_mount_path>
```

```text title="Expected output"
qlist mediaagent prints one MediaAgent name per line (vendor example: client1).
Disk-space output varies by host; see
https://documentation.commvault.com/11.46/commcell-console/qlist_mediaagent.html
```

There is no documented QCommand that reports DDB status. Check DDBs in the CommCell Browser under
**Storage Resources > Deduplication Engines**, or in Command Center.

**If a DDB shows errors or "Resync Required":**
1. Do not delete or move DDB files — this can cause data loss for all dedup-enabled backups on that MA
2. Run a data verification job: **Storage Resources > Deduplication Engines > storage_policy_copy**, right-click the DDB, then **All Tasks > Run Data Verification** ([Performing a Data Verification Operation on Deduplicated Data](https://documentation.commvault.com/11.46/commcell-console/performing_data_verification_operation_on_deduplicated_data.html)). It will not start while a DDB Move, DDB Reconstruction or DDB Space Reclamation job runs against the same storage policy
3. If the DDB volume is full, free or add space before rerunning jobs
4. Contact Commvault support before attempting DDB repair if uncertain

---

## Step 4 — Read log files

Log files are in `<software installation directory>\Log Files` (Windows; typically
`C:\Program Files\Commvault\ContentStore\Log Files`) and under `/var/log/commvault` on new
Linux installations ([Log File Descriptions](https://documentation.commvault.com/11.46/commcell-console/log_file_descriptions.html),
[Files and Folders Created During UNIX Installations](https://documentation.commvault.com/11.46/commcell-console/files_and_folders_created_during_unix_installations.html)).

```bash
# Windows: newest logs first
$logDir = "C:\Program Files\Commvault\ContentStore\Log Files"
Get-ChildItem $logDir | Sort-Object LastWriteTime -Descending | Select-Object -First 10

# CommServe: Server Event Manager log (CommCell Console requests and events)
Select-String -Path "$logDir\EvMgrS.log" -Pattern "error|fail|exception" -CaseSensitive:$false |
  Select-Object -Last 100

# CommServe: Job Manager log (job processing)
Select-String -Path "$logDir\JobManager.log" -Pattern "error|fail" -CaseSensitive:$false |
  Select-Object -Last 50

# MediaAgent (run on the MA host): storage device access and usage
Select-String -Path "$logDir\CVMA.log" -Pattern "error|fail" -CaseSensitive:$false |
  Select-Object -Last 100

# Windows file system client: backup log
Select-String -Path "$logDir\clBackup.log" -Pattern "error|fail" -CaseSensitive:$false |
  Select-Object -Last 100

# Linux: find logs that mention errors
grep -il "error" /var/log/commvault/Log_Files/*.log
```

```text title="Expected output"
Output varies; log names and the processes that write them are listed at
https://documentation.commvault.com/11.46/commcell-console/log_file_descriptions.html
```

---

## Step 5 — Collect logs with Send Log Files

```text
CommCell Console (CommServe):
  1. In the CommCell Browser, right-click the CommServe > All Tasks > Send Log Files
  2. Computers tab: select the CommServe, MediaAgents and clients involved
  3. CommCell Information tab: select the CommServe Database options if support needs them
  4. Machine Information tab: select Logs (optionally Machine Configuration, Job Results)
  5. Output tab: keep "Upload to HTTPS" (default target https://logs.commvault.com/webconsole),
     or choose Output To > Local Path / Network Path
     (the location needs free space double the size of the CommServe database)
  6. Click OK

Always include in the case:
  - Job ID(s) of the failing jobs
  - Failure reason from qlist job -j <job-id> -co r
  - Log files from the time window of the failure
  - DDB state from the Deduplication Engines view
```

Source: [Sending Log Files](https://documentation.commvault.com/11.46/commcell-console/sending_log_files.html).

---

## Log locations

| Component | Log file (process) | Windows path | Linux path |
|---|---|---|---|
| CommServe events / console requests | `EvMgrS.log` (EvMgrS) | `<install dir>\Log Files\EvMgrS.log` | `/var/log/commvault/Log_Files/EvMgrS.log` |
| Job Manager | `JobManager.log` (JobMgr) | `<install dir>\Log Files\JobManager.log` | `/var/log/commvault/Log_Files/JobManager.log` |
| Communications Service | `CVD.log` (cvd) | `<install dir>\Log Files\CVD.log` | `/var/log/commvault/Log_Files/CVD.log` |
| Media & library manager (CommServe) | `MediaManager.log` (MediaManager) | `<install dir>\Log Files\MediaManager.log` | `/var/log/commvault/Log_Files/MediaManager.log` |
| MediaAgent storage access | `CVMA.log` (CVMountd) | `<install dir>\Log Files\CVMA.log` | `/var/log/commvault/Log_Files/CVMA.log` |
| Client backup | `clBackup.log` (clBackup) | `<install dir>\Log Files\clBackup.log` | `/var/log/commvault/Log_Files/clBackup.log` |
| Index Server | `IndexServer.log` (CVODS) | `<install dir>\Log Files\IndexServer.log` | `/var/log/commvault/Log_Files/IndexServer.log` |

---

## See also

- [Commvault — Common Issues](../common-issues/)
- [Commvault — Escalation](../escalation/)
- [Commvault — Health Checks](../../operations/health-checks/)

## Verify resolution

- `qlist jobhistory -c <client> -a <agent_type> -b <backupset> -s <subclient> -js Failed` shows no new failures for the affected subclient
- `qoperation checkready -c <client>` reports the client as accessible for all previously unreachable clients
- The Deduplication Engines view shows no DDB errors and a data verification job completes
- Run a manual backup of the affected subclient from Command Center → confirm it completes with `Completed` status
- Monitor Job Controller for 24 hours to confirm no re-occurrence
