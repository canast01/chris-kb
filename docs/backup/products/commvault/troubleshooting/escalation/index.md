---
tags:
  - commvault
  - troubleshooting
search:
  boost: 1.5
description: "How to escalate Commvault backup issues to Commvault support: what data to collect, how to send log files, step-by-step case creation on the..."
---
# Commvault — Escalation

<div class="kb-summary">
How to escalate Commvault backup issues to Commvault support: what data to collect, how to send log files with Send Log Files, step-by-step case creation on the Commvault portal, and the escalation path when progress stalls.

*Applies to: Commvault 11.44 LTS / 11.46 Innovation*
</div>

---

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "On-Call Engineer" as ENG
participant "Commvault\nSystem" as SYS
participant "Vendor Support" as SUP

ENG -> SYS: Pre-Escalation Self-Check
SYS --> ENG: Output
ENG -> SYS: Step-by-Step Data Collection
SYS --> ENG: Output
ENG -> SYS: How to Open the Case on the Commvault Support Port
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

- **Access required:** Commvault Administrator role on CommServe; access to CommCell Console; Commvault Support Portal (Maintenance Advantage) account at support.commvault.com with an active maintenance contract
- **Do this first:** collect logs with **Send Log Files** before restarting any services or changing configuration. Commvault support will ask for logs in their first response
- **Do NOT restart all Commvault services** at once without guidance — CommServe may be in the middle of an operation; a mass restart can corrupt job state
- **Do NOT run DDB repair** without Commvault directing you to. An incorrect DDB repair can make deduplication data unreadable

---

## Pre-Escalation Self-Check

Run these before opening the case. Many Commvault issues are resolvable without vendor support.

| Check | Where to look | Expected result |
|---|---|---|
| CS release + maintenance release | CommCell Console → Help → About | Note full version (e.g. 11.44.30) |
| CommServe services | Commvault > Process Manager on CommServe host (GxCVD, GxEvMgrS, GxJobMgr) | Running |
| Job failures | CommCell Console → Job Activity Controller | Note failing Job IDs and exact error |
| SQL Server status | Services: SQL Server (Commvault) | Running |
| CommServe DB size | SQL: `SELECT SUM(size)*8/1024 FROM CommServ.sys.database_files` (MB) | Not at max allocated size |
| Disk space on CommServe | `df -h` or `Get-PSDrive` on CommServe host | `C:\` (or install drive) above 15% free |
| MediaAgent status | CommCell Console → Storage Resources → MediaAgents | All MAs show Connected (green) |
| Library space | CommCell Console → Storage Resources → Disk Libraries | Free space > 15% |
| DDB status | CommCell Console → Storage Resources → Deduplication Databases | All DBs show Enabled; no Corrupted |

---

## Step-by-Step Data Collection

### 1. Get the CommServe version and CommCell ID

In CommCell Console: click the **Help** menu → **About CommCell**. Note:
- **Release**: e.g. `11.44` (LTS) or `11.46` (Innovation)
- **Maintenance release**: e.g. `11.44.30`
- **CommCell ID**: the numeric ID shown at the bottom — required for the support case entitlement check

### 2. Get the failing Job ID and exact error text

1. In CommCell Console, click **Job Activity Controller** (or **Reports** → **Job Summary**).
2. Right-click the failing job → **View Events**.
3. Find the error event and copy the full error message text, including the Commvault error code exactly as shown.
4. Note the **Job ID** shown in the job list (a numeric ID like `84321`).

### 3. Collect logs with Send Log Files

1. In the CommCell Browser, right-click the **CommServe** → **All Tasks** → **Send Log Files**.
2. On the **Computers** tab, select the CommServe and any **MediaAgents** and clients involved in the failing jobs.
3. On the **CommCell Information** tab, select the CommServe Database options if support needs them.
4. On the **Machine Information** tab, select **Logs** (and **Job Results** if relevant).
5. On the **Output** tab, keep **Upload to HTTPS** (default target `https://logs.commvault.com/webconsole`), or choose **Output To** a local or network path (it needs free space double the size of the CommServe database).
6. Optionally, on the **Notifications** tab, enter the case number in **Subject (Ticket Number)**.
7. Click **OK**.

Source: [Sending Log Files](https://documentation.commvault.com/11.46/commcell-console/sending_log_files.html). These logs are the most important attachment for the support case.

### 4. Collect the CommServe service logs (for service-level failures)

If CommServe services are down or failing to start:

```powershell
# CommServe log directory (default install path)
$logdir = "C:\Program Files\Commvault\ContentStore\Log Files"

# Server Event Manager and Job Manager logs
Get-ChildItem "$logdir\EvMgrS.log", "$logdir\JobManager.log" | Select-Object Name, Length, LastWriteTime

# Copy them to a temp location
Copy-Item "$logdir\EvMgrS.log" "C:\Temp\EvMgrS-$(Get-Date -Format 'yyyyMMdd').log"
Copy-Item "$logdir\JobManager.log" "C:\Temp\JobManager-$(Get-Date -Format 'yyyyMMdd').log"

# Also collect Windows Application event entries from Commvault sources
Get-EventLog -LogName Application -Source "*Commvault*" -Newest 50 |
  Select-Object TimeGenerated, EntryType, Source, EventID, Message |
  Out-File "C:\Temp\commvault-events-$(Get-Date -Format 'yyyyMMdd').txt"
```

### 5. Write the timeline

```text
CommServe version: 11.44.30
CommCell ID: 12345
CommServe host: cs01.corp.local
Issue first observed: 2026-06-14 02:15 UTC (nightly backup run)
Last known good backup: 2026-06-13 02:30 UTC
Changes in 24h before the issue:
  - 2026-06-13 20:00: CommServe 11.44.20 → 11.44.30 maintenance release applied
  - 2026-06-14 02:15: All backup jobs failed with error <error code from job events>
  - 2026-06-14 02:30: CommServe service shows Running; MAs show Connected in console
Error: <exact error text and code from job events>
Job IDs failing: 84321, 84322, 84323 (all production backup jobs)
Steps already taken:
  - Confirmed MA service is running on ma01.corp.local
  - Checked network: CommServe can ping ma01.corp.local
  - Did NOT restart any services or run DDB repair
Blast radius: All 150 production VMs unprotected for 24h; restore not tested
```

---

## How to Open the Case on the Commvault Support Portal

1. Go to **support.commvault.com** (Support Portal, Maintenance Advantage) and sign in. If you have a current maintenance contract but no login, email `support@commvault.com` with your CommCell ID and contact details; credentials arrive within 24-48 hours.

2. Click the **Case Management** link to open a new case.

3. Select your product and the CommServe release and maintenance release from Step 1.

4. Enter the **CommCell ID** from Step 1. It is used to validate your support entitlement.

5. Under **Severity**, choose the level that matches the business impact. Commvault defines the levels in section 2.2.9 of the [Global Customer Support Services Guide](https://support.commvault.com/AdditionalInfo/GlobalTechnicalSupportGuide). Severity 0 (Catastrophic) cases cannot be opened through the portal; call support directly. Severity 1 (Critical) needs a valid business reason. Severity can be changed on the portal only after the first response.

6. In the **Summary** field: product + symptom + scope. Example: `CV 11.44.30 — all backup jobs failing after maintenance release update, 150 VMs unprotected`.

7. In the **Description** field, paste:
   - CommServe release and maintenance release from Step 1
   - CommCell ID
   - The exact error text and Job IDs from Step 2
   - The timeline from Step 5

8. Submit the case. The confirmation email includes the case number and a link to upload logs with the HTTP log uploader. Upload the logs from Step 3 promptly.

9. **For critical issues:** call Commvault support after submission. Regional phone numbers are listed in the [Global Customer Support Services Guide](https://support.commvault.com/AdditionalInfo/GlobalTechnicalSupportGuide).

---

## Escalation Path

![Commvault — Escalation — Diagram](../../../../../assets/backup-commvault-troubleshooting-escalation-diagram.svg)

---

## What NOT to Do

| Do NOT do this | Why | What to do instead |
|---|---|---|
| Run DDB repair without Commvault guidance | Can make deduplication data unreadable if run incorrectly | Describe the DDB status in the case; let Commvault direct the exact repair command |
| Delete failed jobs from Job History | Destroys the diagnostic data Commvault needs; error events are tied to the job record | Leave Job History intact; just note the Job IDs in the case |
| Restart all Commvault services at once | May abort an in-progress operation; can corrupt job state | Only restart specific services if Commvault instructs you to |
| Upgrade CommServe mid-incident | Adds variables; may change log format; upgrade may be blocked by the current issue | Freeze all upgrades until the case is resolved |
| Clear Commvault log files | Destroys the log content Commvault support needs | Run Send Log Files first; do not clear logs during the case |
| Rebuild the DDB index without guidance | Full index rebuild may fail if underlying disk is faulty | Report DDB state to Commvault; let them direct the recovery |

---

## Useful Commands for Case Updates

```powershell
# CommServe service status: use Commvault > Process Manager > Services tab (Windows)
# or, on a Linux CommServe/MediaAgent:
#   commvault -all list

# CommServe logs — recent errors
$log = "C:\Program Files\Commvault\ContentStore\Log Files\EvMgrS.log"
Select-String -Path $log -Pattern "error|fail|exception" | Select-Object -Last 50

# Disk space on backup repositories
Get-PSDrive -PSProvider FileSystem | Select-Object Name, @{N='UsedGB';E={[math]::Round($_.Used/1GB,1)}}, @{N='FreeGB';E={[math]::Round($_.Free/1GB,1)}}

# CommServe DB size (run in SQL Server Management Studio on CommServe SQL instance)
# SELECT name, SUM(size)*8/1024 AS 'SizeMB' FROM sys.database_files GROUP BY name
```

---

## Support SLA Reference

Initial response targets for web-submitted cases, from section 3.2 of the
[Global Customer Support Services Guide (March 2025)](https://support.commvault.com/AdditionalInfo/GlobalTechnicalSupportGuide):

| Severity | Web-submitted initial response |
|---|---|
| Sev 0 — Catastrophic | Cannot be opened via the portal; call directly (Enterprise Success customers only) |
| Sev 1 — Critical | 1 hour |
| Sev 2 — High | 2 hours |
| Sev 3 — Medium | 3 hours |
| Sev 4 — Low | Next business day |

Full severity definitions and the contract-specific response matrix are in sections 2.2.8 and 2.2.9 of the same guide.

---

## See also

- [Commvault — Diagnostics](../diagnostics/)
- [Commvault — Common Issues](../common-issues/)

---

## Verify resolution

- Check **Commvault > Process Manager** (Windows) or run `commvault -all list` (Linux) on CommServe and all MAs — all services show Running
- Manually trigger a backup job for one of the previously failing workloads and confirm it completes with `Completed` status
- Check CommCell Console → Job Activity Controller and confirm no jobs show `Failed` status
- Verify DDB status: CommCell Console → Storage Resources → Deduplication Engines — no DDB errors
- Check CommCell Console → Storage Resources → MediaAgents — all MAs show Connected (green)
- Monitor the next two scheduled backup runs to confirm the fix is stable before closing the case
