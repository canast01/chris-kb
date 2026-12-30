---
tags:
  - commvault
  - troubleshooting
  - logs
description: "Find the cause of a Commvault problem: job reason, events, readiness check, log files with their names, and tests of network and storage."
---
# Commvault — Diagnostics

<div class="kb-summary">
How to find the cause, step by step, and which log to read.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
j: "Job: reason"
e: "Events"
r: "Check\nreadiness"
l: "Log files"
s: "Support"
j -> e -> r -> l -> s
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a Commvault role that sees jobs. Root or administrator on the server, for its logs
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

## Go From Big to Small

1. **What works, and what doesn't?** One server, one plan, one MediaAgent, or all?
2. **When did it last work?** What changed since then? Look at **Monitor > Audit trail**
3. **The job:** **Monitor > Jobs**, open it, read the reason. Write down the job number and the error code
4. **Events:** **Monitor > Events**, around the same time
5. **Readiness:** menu of the server, **Check readiness**
6. **Logs:** search for the job number

## Where the Logs Are

| System | Folder |
|---|---|
| Linux | `/var/log/commvault/Log_Files` |
| Windows | `C:\Program Files\Commvault\ContentStore\Log Files` |

These are the usual places. On Linux, `commvault -all status` shows the real one.

| Log | On | What it tells you |
|---|---|---|
| `JobManager.log` | CommServe | Why a job starts, waits or stops |
| `EvMgrS.log` | CommServe | Messages between the console and the CommServe |
| `commserveDR.log` | CommServe | The DR backup |
| `DataAging.log` | CommServe | What is cleaned up |
| `MediaManager.log` | CommServe | Storage and space |
| `CVD.log` | Every server | The base service, and connections |
| `cvfwd.log` | Every server | The tunnel on 8403 |
| `CVMA.log` | MediaAgent | Storage devices that this server uses |
| `CVPerfMgr.log` | MediaAgent | Speed of backups and copies |
| `clBackup.log` | Protected server | The backup of files |
| `cvsecurity.log` | Linux MediaAgent | Ransomware protection |
| `Install.log` | Every server | Installation and updates |

More: [All log files](https://documentation.commvault.com/11.44/commcell-console/log_file_descriptions.html).

**Search for a job:**

=== "Linux"

    ```bash
    cd /var/log/commvault/Log_Files
    grep -l '<job_id>' *.log
    grep '<job_id>' JobManager.log | tail -50
    ```

=== "Windows"

    ```powershell
    Set-Location 'C:\Program Files\Commvault\ContentStore\Log Files'
    Select-String -Path *.log -Pattern '<job_id>' | Select-Object -Last 50
    ```

Logs are overwritten when they are full. **Save them soon after the error.**

## Test the Connection

```bash
getent hosts <other_server>
nc -zv <other_server> 8400
nc -zv <other_server> 8403
```

Test it **in both directions**. From the CommServe, for a full report:

```bash
qoperation checkready -c <client> -dt > ready.html
```

Commvault also has its own [network test tool](https://documentation.commvault.com/11.44/commcell-console/checking_network_connectivity_using_network_test_tool.html). It measures the speed too.

## Test the Storage

On the MediaAgent:

```bash
df -h
df -i
mount | grep <backup_folder>
```

Then **Validate** the folder in Command Center: [the steps](https://documentation.commvault.com/11.44/software/validating_mount_path.html).

## It's Slow

Where is the brake? Look in the job: it shows how much time went into reading, the network, and writing.

| Slow part | Look at |
|---|---|
| Reading | The disk of the server, antivirus, many small files |
| Network | The way between server and MediaAgent, other traffic |
| Writing | The storage, or too many jobs at once |
| Deduplication | The SSD of its database. It must be fast, and only for this |

More: [Tuning](https://documentation.commvault.com/11.44/commcell-console/basic_tuning_suggestions_to_maximize_backup_performance.html).

## See also

- [Common Issues](../common-issues/index.md)
- [Escalation](../escalation/index.md)
- [Command Line](../../operations/cli-reference/index.md)
