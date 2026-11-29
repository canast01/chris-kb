---
tags:
  - commvault
  - operations
description: "CLI Reference reference covering Backup Job Lifecycle, Backup Operations, Restore Operations, Clients & Policies, CommServe Maintenance and 1 more..."
---
# Commvault — CLI Reference

<div class="kb-summary">
CLI Reference reference covering Backup Job Lifecycle, Backup Operations, Restore Operations, Clients & Policies, CommServe Maintenance and 1 more sections.

*Applies to: Commvault 11.44 LTS / 11.46 Innovation (and supported LTS 11.36, 11.40)*
</div>

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Timing:** safe to run during business hours unless a step is marked ⚠ (causes interruption)
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Backup Job Lifecycle

From schedule trigger to media write, every CommVault backup job moves through a defined sequence of states.

```mermaid
sequenceDiagram
    participant Sched as Scheduler (CommServe)
    participant JM as Job Manager
    participant Client as Client Agent
    participant MA as MediaAgent
    participant DDB as DDB (dedup store)
    participant Storage as Storage Library

    Sched->>JM: Trigger job per schedule policy
    JM->>Client: Initiate backup — send job token
    Client->>Client: Quiesce filesystem / app (VSS)
    Client->>MA: Stream data (CVD 8400 or tunnel 8403)
    MA->>DDB: Deduplicate data blocks
    DDB-->>MA: Unique blocks only
    MA->>Storage: Write to primary copy (disk library)
    Storage-->>MA: Write confirmed
    MA-->>JM: Job complete — update catalog
    JM-->>Sched: Job status: Completed
    note over MA,Storage: Auxiliary copy job (separate schedule)\ncopies from primary to secondary (offsite/tape/cloud)
```

---

## Restore Operations

### Restore Workflow Decision Tree

```d2
direction: right

q1: "q1" {shape: rectangle}
volumeRestore: "Volume-level restore\nrestore XML via\nqoperation execute -af" {shape: rectangle}
vmRestore: "Full VM restore\n(VSA subclient" {shape: rectangle}
appRestore: "Application-aware restore\nPoint-in-time log replay\nor granular item restore" {shape: rectangle}
q2: "q2" {shape: rectangle}
winFlr: "File-level restore\nbrowse from catalog\nrestore XML via qoperation execute" {shape: rectangle}
linFlr: "File-level restore\nbrowse from catalog\nrestore XML via qoperation execute" {shape: rectangle}
verifyDest: "Verify destination\nhas sufficient space" {shape: rectangle}
execute: "Execute restore\nMonitor in Job Controller" {shape: rectangle}
validate: "Validate restored\ndata integrity" {shape: rectangle}
restoreStart: "Restore request received" {shape: rectangle}

q1 -> volumeRestore
q1 -> vmRestore
q1 -> appRestore
q2 -> winFlr
q2 -> linFlr
volumeRestore -> verifyDest
vmRestore -> verifyDest
appRestore -> verifyDest
winFlr -> verifyDest
linFlr -> verifyDest
verifyDest -> execute
execute -> validate
```

Always verify destination and time range before executing a restore.

The old `qoperation restore` QCommand is deprecated; command-line restores are now run from XML
files with `qoperation execute -af <restore_xml>` (see the
[obsolete commands list](https://documentation.commvault.com/11.44/commcell-console/command_line_interface_obsolete_commands.html)).
Use `qlist job` to watch the restore once it is submitted.

```bash
# List active restore jobs (without -j, qlist job shows only active jobs)
qlist job -jt restore

# Show the failure/pending reason for one job (any status)
qlist job -j <job_id> -co r
```

```text title="Expected output"
Output varies; see https://documentation.commvault.com/11.46/commcell-console/qlist_job.html
When no jobs match the filter, qlist job returns: No jobs to display
```

---

## Clients & Policies

Manage client registration, storage policies, and schedules.

```bash
# List all clients (name, OS, active state)
qlist client

# List storage policies
qlist sp

# List weekly/daily schedules
qlist schedule

# List MediaAgents
qlist mediaagent

# Check client readiness (summary report, HTML)
qoperation checkready -c <client_name> -sm > checkready_summary.html

# List backup sets for a client and agent type
qlist backupset -c <client_name> -a <agent_type>
```

```text title="Expected output (vendor documentation examples)"
qlist client:
 NAME          OS                   ACTIVE
 ----          --                   ------
 spock         Windows Server 2003  Yes
 copper-Irina  Windows Server 2003  No

qlist sp:
 policy1

qlist schedule:
 TIME          BACKUPJOBS  RESTOREJOBS  ADMINJOBS
 Sun 12:30:45  0           0            4

qlist mediaagent:
 client1

qlist backupset:
 defaultBackupSet
 bs1
```

!!! note "Verified syntax"
    `qlist sp`, `qlist schedule`, `qlist mediaagent`, `qoperation checkready` and
    `qlist backupset` are documented under
    [CommServe QCommands](https://documentation.commvault.com/11.46/commcell-console/qlist_client.html).
    Run `qlogin` first. Errors are printed as `"<command>: Error errorcode : errordescription"`.
    No documented qlist QCommand reports DDB status; check DDBs in Command Center or the CommCell Console.

---

## CommServe Maintenance

Database backup and health tasks for CommServe.

```bash
# Start a full disaster recovery (DR) backup of the CommServe database
qoperation drbackup -t Q_FULL

# Linux CommServe: list running Commvault services
commvault -all list
```

```text title="Expected output (vendor documentation examples)"
qoperation drbackup returns the DR backup job ID:
175

commvault -all list:
| Service   | PID  | Description                      |
| cvd       | 3826 | Commvault Communications Service |
| ClMgrS    | 3824 | Commvault Client Event Manager   |
```

On Windows, view and restart services from **Commvault > Process Manager**
([Viewing Services on Windows](https://documentation.commvault.com/v11/software/viewing_services_on_windows.html)).
Sources: [qoperation drbackup](https://documentation.commvault.com/11.46/commcell-console/qoperation_drbackup.html),
[Commands to Control Services on UNIX Clients](https://documentation.commvault.com/11.46/commcell-console/commands_to_control_services_on_unix_clients.html).

---

## REST API

Most operations are also available via the REST API. Since Platform Release 2024E,
`webconsole/api` calls are directed to `commandcenter/api`
([Available Web Services](https://documentation.commvault.com/11.40/software/available_web_services_for_rest_api.html)).

```bash
# Authenticate and get a token (password must be Base64 UTF-8 encoded)
curl -X POST "https://<CommandCenterHost>/commandcenter/api/Login" \
  -H "Accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"<base64-password>"}'

# List all clients
curl -X GET "https://<CommandCenterHost>/commandcenter/api/Client" \
  -H "Accept: application/json" \
  -H "Authtoken: <token>"

# List active jobs
curl -X GET "https://<CommandCenterHost>/commandcenter/api/Job?jobCategory=Active" \
  -H "Accept: application/json" \
  -H "Authtoken: <token>"
```

```text title="Expected output"
Output varies; see https://documentation.commvault.com/11.46/software/rest_api_authentication_post_login.html
The Login response includes a "token" value (it starts with "QSDK "); send it in the
Authtoken header of every later request. The token expires after 30 minutes of inactivity.
```

!!! note "Verified parameters"
    `GET /Job` takes `jobCategory` (Active, Finished, All) and `jobFilter` (job type, for
    example `backup,restore`); see
    [REST API - GET Job](https://documentation.commvault.com/11.40/commcell-console/rest_api_get_job.html)
    and [REST API - GET Client](https://documentation.commvault.com/11.40/commcell-console/rest_api_get_client.html).

---

## Verify

- **Job status:** confirm backup job completed with status Success (not Warning)
- **Recovery test:** restore a single file or VM from the new backup to confirm restorability
- **Retention:** verify old recovery points are expiring per the configured retention policy

---

## See also

- [Commvault — Procedures](../procedures/)
- [Commvault — Scripts](../scripts/)
- [Commvault — Health Checks](../health-checks/)
