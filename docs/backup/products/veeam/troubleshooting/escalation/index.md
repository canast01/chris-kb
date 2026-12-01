---
tags:
  - troubleshooting
  - veeam
search:
  boost: 1.5
description: "How to escalate Veeam backup issues to Veeam support: what data to collect, how to export the log bundle, step-by-step case creation on the Veeam portal..."
---
# Veeam — Escalation

<div class="kb-summary">
How to escalate Veeam backup issues to Veeam support: what data to collect, how to export the log bundle, step-by-step case creation on the Veeam portal, and the escalation path when progress stalls.

*Applies to: Veeam Backup & Replication v13 (13.1.2) · VBR 12.3 (legacy)*
</div>

---

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "On-Call Engineer" as ENG
participant "Veeam\nSystem" as SYS
participant "Vendor Support" as SUP

ENG -> SYS: Pre-Escalation Self-Check
SYS --> ENG: Output
ENG -> SYS: Step-by-Step Data Collection
SYS --> ENG: Output
ENG -> SYS: How to Open the Case on the Veeam Support Portal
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

- **Access required:** Backup Administrator role on the Veeam Backup Server; access to VBR Console; Veeam support account (my.veeam.com) with active support entitlement
- **Do this first:** collect all data below before retrying the job or changing configuration. Veeam will ask for the log bundle in their first response
- **Do NOT retry the failing job** repeatedly — each retry session overwrites the most recent session log and makes it harder to diagnose the root cause
- **Do NOT clear VBR logs** or job history during an active investigation — the logs are the primary diagnostic data

---

## Pre-Escalation Self-Check

Run these before opening the case. Many Veeam issues are resolvable without vendor support.

| Check | Where to look | Expected result |
|---|---|---|
| Veeam version | VBR Console → Help → About, or `Get-VBRBackupServerInfo` | Note full build (e.g. 13.1.2.57) |
| Job failure error | VBR Console → Jobs → select job → Session → scroll to failed task | Read exact error text |
| Proxy status | VBR Console → Backup Infrastructure → Backup Proxies | All proxies show Available |
| Repository space | VBR Console → Backup Infrastructure → Backup Repositories | Free space > 15% |
| Backup Server Windows Event Log | Event Viewer → Application + System logs around failure time | Note any unexpected errors |
| vSphere connectivity | VBR Console → Managed Servers → right-click vCenter → Rescan | Completes without error |
| CBT status (if incremental failing) | PowerShell: `Get-VM <vmname> | Select Name, @{N='CBT';E={$_.ExtensionData.Config.ChangeTrackingEnabled}}` | Should be True for tracked VMs |
| Repository path accessible | From Backup Server: test-path the repository UNC path | Path resolves and is writable |

---

## Step-by-Step Data Collection

### 1. Get the Veeam version and build number

In VBR Console: click the **Help** menu → **About**. Note the full build number (example: `13.1.2.57`; builds are listed in [Veeam KB2680](https://www.veeam.com/kb2680)). Include this in the case description.

### 2. Get the job session ID and exact error text

1. In VBR Console, click **Jobs** (left panel) → right-click the failing job → **Statistics**.
2. In the session view, click the failed task (the VM or workload that failed).
3. Copy the full error message including error code (example: `Error: The process cannot access the file because it is being used by another process. Failed to read CBT data.`).
4. Note the **Session ID** shown at the top of the session statistics window.

### 3. Export the Veeam log bundle

1. In the VBR Console main menu, select **Help > Support Information** — this launches the Export Logs wizard.
2. At the **Scope** step: for backup/replication job failures select **Export logs for this job**; for restore and other issues select **Export all logs for selected components** and pick the related servers.
3. At the **Date Range** step, collect logs for the last N+1 days (N = days since the issue occurred).
4. At the **Location** step, note the destination folder — by default `C:\temp\logs` on the backup server.
5. Click **Apply**; when finished, **Open folder** shows the .zip to attach to the case.

Sources: <https://www.veeam.com/kb1832>, <https://helpcenter.veeam.com/docs/vbr/userguide/export_logs_destination.html>

This ZIP file is the most important attachment for the support case. It contains all service logs, job session data, and configuration snapshots.

### 4. Write the timeline

```text
Veeam version: 13.1.2.57
Backup Server: veeam-backup-01.corp.local
Job name: VMware_Gold_Production
Session ID: a7f2c4b1-...
Error text: "Failed to read CBT data (code 10040)" — exact copy from session stats
Issue first observed: 2026-06-14 02:15 UTC (nightly backup run)
Last known good backup: 2026-06-13 02:30 UTC (all VMs successful)
Changes in the 24h before the issue:
  - 2026-06-13 18:00: vCenter 8.0 U2b → U2c patched
  - 2026-06-14 01:00: SOBR performance tier capacity extended
Steps already taken:
  - Manually triggered a retry: failed with same error
  - Checked repository space: 22% free
  - Proxy shows Available in console
Blast radius: 47 VMs in the backup job failed; no successful backup for 24h
```

---

## How to Open the Case on the Veeam Support Portal

1. Go to **my.veeam.com** and sign in with your Veeam account. If you do not have one: click **Register** and use your company email — entitlement is linked to your Veeam license.

2. Click **Open a Case** or navigate to **Support Cases** → **New Case**.

3. Under **Product**, select **Veeam Backup & Replication**.

4. Under **Version**, select your exact version from the drop-down (e.g. `13.1`).

5. Under **Platform / Hypervisor**, select your environment (VMware vSphere, Hyper-V, Physical, etc.).

6. Under **Severity**, select:
   - **Severity 1 — Critical**: Active data loss (backup data known corrupt); restore is failing in an active DR scenario; entire backup infrastructure is offline; no workaround exists
   - **Severity 2 — High**: All backup jobs failing; backup chain broken; significant data protection gap but no immediate data loss
   - **Severity 3 — Medium**: Some jobs failing; single VM or job affected; workaround exists or impact is limited
   - **Severity 4 — Low**: How-to question, configuration advice, or non-urgent inquiry

7. In the **Summary** field: product + symptom + scope. Example: `VBR 13.1 — CBT read error on 47 VMware VMs since nightly run 2026-06-14 02:15 UTC; no backup for 24h`.

8. In the **Description** field, paste:
   - The Veeam version and build from Step 1
   - The job name and Session ID from Step 2
   - The exact error text from Step 2
   - The timeline from Step 4
   - Steps already tried

9. Under **Attachments**, upload the log bundle ZIP from Step 3.

10. Click **Submit**. You will receive a case number immediately by email.

11. **Severity 1 only:** call Veeam support after submission — phone support requires an existing case number from the Customer Portal; use the regional numbers listed on my.veeam.com. State "Severity 1 — active DR restore failing" at the start of the call ([Veeam Customer Support Guide](https://www.veeam.com/legal/support-policy.html), section 5.4).

---

## Escalation Path

![Veeam — Escalation — Diagram](../../../../../assets/backup-veeam-troubleshooting-escalation-diagram.svg)

---

## What NOT to Do

| Do NOT do this | Why | What to do instead |
|---|---|---|
| Delete failed restore points to "fix" the chain | Permanent data loss if those are your only backups for that period | Let Veeam support guide the chain repair procedure |
| Re-run the failing job multiple times | Creates multiple failed sessions; each retry can overwrite diagnostic log state | Run once to confirm the failure, then stop and open a case |
| Run Health Check on the failing chain mid-incident | Can attempt reads that fail and extend the incident | Wait for Veeam support to advise on Health Check timing |
| Clear VBR log files from the Backup Server | Destroys diagnostic data that Veeam support needs | Leave logs in place; export via the Support Information wizard |
| Reset CBT without Veeam guidance | Forces full backup; may not fix underlying issue | Let Veeam confirm whether CBT reset is the correct action |
| Upgrade Veeam mid-incident | Adds variables; may change log format for the case | Freeze all changes until the case is resolved |

---

## Useful Commands for Case Updates

```powershell
# From Veeam Backup Server PowerShell (run as Administrator)
# Connect to VBR server
Connect-VBRServer -Server localhost

# List failed sessions in last 24 hours
Get-VBRBackupSession | Where-Object {$_.Result -eq "Failed" -and $_.CreationTime -gt (Get-Date).AddHours(-24)} |
  Select-Object JobName, CreationTime, EndTime, Result | Format-Table -AutoSize

# Show a specific session (Log property = session log records)
Get-VBRBackupSession -Id '<session-id>' | Select-Object -ExpandProperty Log

# Per-VM task results for the session
Get-VBRBackupSession -Id '<session-id>' | Get-VBRTaskSession

# Proxy and repository inventory
Get-VBRViProxy | Select-Object Name, Host
Get-VBRBackupRepository | Select-Object Name, FriendlyPath
```

---

## Support Tiers and SLA Reference

| Program | Sev 1 target response | Hours | Notes |
|---|---|---|---|
| Basic | 2 business hours | Mon–Fri 8 a.m.–8 p.m. (customer local) | One year included with the license purchase |
| Production | 1 hour | 24/7/365 | All production sockets must be on Production Support |
| Premier | 30 minutes | 24/7/365 | Support Account Manager during local business hours |

Source: Veeam Customer Support Guide, sections 3 and 4 — <https://www.veeam.com/legal/support-policy.html>. Sev 2/3/4 targets: Production 3/6/8 hours, Basic 8/12/24 business hours, Premier 30 minutes.

---

## See also

- [Veeam — Diagnostics](../diagnostics/)
- [Veeam — Common Issues](../common-issues/)

---

## Verify resolution

- The failing job runs successfully and all expected VMs complete with status `Success`
- Check the latest session statistics: no tasks in `Warning` or `Failed` state
- Verify the backup chain integrity: VBR Console → Backup → right-click repository → Check → verify restore points are consistent
- Confirm last restore point timestamp is within the expected RPO window
- Run a test restore of one VM from the new restore point and confirm it powers on successfully
- Monitor the next 2 backup runs to confirm the fix is stable
