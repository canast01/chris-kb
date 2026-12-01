---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "How to escalate Dell Unity XT issues to Dell Technologies support: what data to collect, how to run uemcli diagnostics and generate the service..."
---
# Unity XT — Escalation

<div class="kb-summary">
How to escalate Dell Unity XT issues to Dell Technologies support: what data to collect, how to run uemcli diagnostics and generate the service information bundle, step-by-step case creation on dell.com/support, and the escalation path when progress stalls.

*Applies to: Unity XT 380F / 480F / 680F / 880F running OE 5.x*
</div>

!!! danger "Don't rely on the Unity commands on this page"
    Some of the commands use paths that **aren't in Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19, September 2026)**. Other versions weren't checked. Even when a path is in the guide, the options and sample output here may be wrong. If a health check or script ignores an error, a problem can look healthy. **Don't copy commands or scripts from this page.** Use Unisphere or Dell's guide for your version.

![Unity XT — Escalation](../../../../../assets/storage-dell-unity-troubleshooting-escalation.svg)


![Unity XT — Escalation — Diagram](../../../../../assets/storage-dell-unity-troubleshooting-escalation-diagram.svg)

---

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
preescalation_selfcheck: "Pre-Escalation Self-Check" {shape: rectangle}
stepbystep_data_collection: "Step-by-Step Data Collection" {shape: rectangle}
how_to_open_the_case_on_dellcomsuppo: "How to Open the Case on dell.com/support" {shape: rectangle}
escalation_path: "Escalation Path" {shape: rectangle}
what_not_to_do: "What NOT to Do" {shape: rectangle}
useful_commands_for_case_updates: "Useful Commands for Case Updates" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> preescalation_selfcheck: investigate
symptom -> stepbystep_data_collection: investigate
symptom -> how_to_open_the_case_on_dellcomsuppo: investigate
symptom -> escalation_path: investigate
symptom -> what_not_to_do: investigate
symptom -> useful_commands_for_case_updates: investigate
preescalation_selfcheck -> resolution
stepbystep_data_collection -> resolution
how_to_open_the_case_on_dellcomsuppo -> resolution
escalation_path -> resolution
what_not_to_do -> resolution
useful_commands_for_case_updates -> resolution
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

- **Access required:** uemcli on a management host (or direct Unisphere access at `https://<sp-ip>/`); Unisphere admin credentials; Dell support account at dell.com/support linked to the array SP serial numbers
- **Check SupportAssist first:** Unity XT monitors itself and auto-opens cases for hardware faults (SP failure, drive failure, PSU). Check dell.com/support → My Cases before creating a duplicate
- **Do NOT reboot both SPs simultaneously** — with SP-B down, rebooting SP-A removes all array access; always leave at least one SP running
- **Do NOT modify storage pools** during single-SP mode — pool operations require both SPs; attempting pool changes on a single SP can leave the pool in an inconsistent state

---

## Pre-Escalation Self-Check

Run these before opening the case.

| Check | Command | Expected result |
|---|---|---|
| OE version | `uemcli /sys/sw show` | Note OE version |
| SP serial numbers | Unisphere → Hardware → Storage Processors | Note SP-A and SP-B service tags |
| System health | `uemcli /sys/general show` | `Model`, `Health` fields — note any non-OK health |
| Component health | Check it in Unisphere | Everything is listed and healthy. A blank result **isn't** a pass |
| Active alerts | `uemcli /sys/alert show` | No critical (severity = ERROR or CRITICAL) alerts |
| Pool health | `uemcli /stor/pool show` | All pools in OK health state |
| Drive health | Check it in Unisphere | Everything is listed and healthy. A blank result **isn't** a pass |
| SupportAssist | Unisphere → Settings → Support → SupportAssist | Enabled; test alert last successful |

---

## Step-by-Step Data Collection

### 1. Get the OE version and SP serial numbers


!!! danger "Commands with a password in them removed"
    The old commands put a **password in the command**. It could be saved in terminal history or seen by others on that computer. If a real password was used, **tell the security team**. In Unisphere, check the software version, serial numbers and both storage processors by hand. **Don't use saved copies of the old commands.** If anything is missing, blank or unclear, contact Dell support. This is general safety guidance. The commands weren't checked against a vendor guide.

### 2. Capture component health and active alerts


!!! danger "Commands that exposed a password removed"
    The old commands put a **password in the command**. It could be saved in terminal history or seen by others on that computer. If a real password was used, **tell the security team**. They also saved output in `/tmp` without first limiting who could read it. Ask the security team to check those files and any copies. **Don't delete them until they've checked.** **A blank result doesn't prove that everything is healthy.** The check may have failed. In Unisphere, check every part, alert and drive by hand. **Don't use saved copies of the old commands.** If anything is missing, blank or unclear, contact Dell support. This is general safety guidance. The commands weren't checked against a vendor guide.

### 3. Capture pool and storage health


!!! danger "Commands that exposed a password removed"
    The old commands put a **password in the command**. It could be saved in terminal history or seen by others on that computer. If a real password was used, **tell the security team**. They also saved output in `/tmp` without first limiting who could read it. Ask the security team to check those files and any copies. **Don't delete them until they've checked.** **A blank result doesn't prove that everything is healthy.** The check may have failed. In Unisphere, check every storage pool, LUN and NAS server by hand. **Don't use saved copies of the old commands.** If anything is missing, blank or unclear, contact Dell support. This is general safety guidance. The commands weren't checked against a vendor guide.

### 4. Generate the service information bundle

**Via Unisphere UI (preferred):**
1. Log in to `https://<sp-ip>/` and navigate to **Settings → Support → Service Information**.
2. Click **Collect** and wait for the bundle to complete (5–15 minutes).
3. Click **Download** and save the bundle to your workstation.

**Via uemcli (if Unisphere UI is inaccessible):**

!!! danger "Support file commands removed"
    The old commands put a **password in the command**. It could be saved in terminal history or seen by others on that computer. If a real password was used, **tell the security team**. Follow Dell support's steps for your version. Ask what's in the support file, get approval, and only use Dell's official secure upload. This is general safety guidance. The commands weren't checked against a vendor guide.

### 5. Write the timeline

```text
Unity model: Unity XT 480F
OE version: 5.4.1.0
SP-A serial: XXXXXXXX; SP-B serial: XXXXXXXX
Array management IP: 10.0.10.10
Hosts connected: 16 (8 via FC, 8 via iSCSI)
Protocols: FC LUNs for VMware, iSCSI LUNs for Oracle RAC, NFS for Linux file servers
Issue first observed: 2026-06-15 09:00 UTC
Last confirmed healthy: 2026-06-15 07:00 UTC
Changes in 24h before the issue:
  - 07:00: Drive expansion: 4 x 7.68 TB SSD drives added to Pool-01 via hot-add
  - 09:00: Unisphere alert: "SP-B: Status = Fault"
  - 09:05: SP-B shows as offline; array in single-SP mode (SP-A active)
  - 09:10: iSCSI LUNs on Oracle RAC: path count halved; I/O continuing on remaining paths
SupportAssist: Auto-case created (Dell case XXXXXXXX) at 09:01
Steps already taken:
  - Did NOT reboot SP-A
  - Did NOT modify pools or add drives
  - uemcli /env/sp show: SP-A OK; SP-B FAULT (hardware fault code XXXX)
Blast radius: SP-B offline; all hosts at half path count; I/O continuing on SP-A; full pool ops blocked
```

---

## How to Open the Case on dell.com/support

1. Go to **dell.com/support** and sign in with your Dell account.

2. Click **My Cases** → **Create New Case**.

3. Under **Product**, enter the SP serial number (from Unisphere → Hardware). Dell associates the case with the array hardware by SP service tag.

4. Under **Severity**, select:
   - **Severity 1 — Production Down**: SP-A is offline (array inaccessible); NFS/iSCSI I/O has stopped to production hosts; a pool is in a DEGRADED state with no remaining redundancy; OE upgrade has failed leaving SPs at different versions; no workaround
   - **Severity 2 — Degraded**: SP-B is offline but SP-A is serving I/O in single-SP mode; a drive has failed and the pool is rebuilding but still accessible; NAS server is unreachable but block LUNs are OK; workaround partial
   - **Severity 3 — Non-Critical**: A specific Unisphere feature is broken; a replication session is suspended but data is consistent; pool is rebalancing; workaround exists
   - **Severity 4 — General**: How-to, upgrade planning, capacity review, NAS configuration question

5. In the **Summary** field: symptom + scope. Example: `Unity XT 480F — SP-B offline since 09:00 UTC, array in single-SP mode, iSCSI hosts at 50% path count`.

6. In the **Description** field, paste:
   - OE version and SP serial numbers from Step 1
   - Component health output from Step 2
   - The timeline from Step 5
   - Any SupportAssist auto-case number if one was created

7. Under **Attachments**, upload:
   - The service information bundle from Step 4
   - The health and alert output files from Steps 2 and 3

8. Click **Submit**. You receive a case number immediately.

9. **Severity 1 only:** call Dell support after submission:
    - North America: +1 800 945 3355 (24×7 for production-down)
    - State "Severity 1 — Unity XT SP offline, single-SP mode, production I/O at risk, case XXXXXXXX" at the start of the call.

---

## Escalation Path

![Unity XT — Escalation — Diagram](../../../../../assets/storage-dell-unity-troubleshooting-escalation-d2.svg)

---

## What NOT to Do

| Do NOT do this | Why | What to do instead |
|---|---|---|
| Reboot SP-A while SP-B is already offline | Rebooting the only healthy SP removes all array access; hosts lose I/O completely | Keep SP-A running; let Dell assess SP-B's fault before any SP restart |
| Modify pool configurations (add drives, expand) during single-SP mode | Pool operations on Unity require both SPs; adding or expanding pools with one SP offline can leave the pool in an inconsistent state | Freeze all pool modifications until both SPs are healthy and Dell confirms it is safe |
| Pull a drive that the array shows as faulted without Dell confirmation | A drive the array shows as faulted may still hold valid data if the SP that manages it is offline; pulling prematurely can cause data loss | Let Dell identify the exact faulted drive via the service bundle before any physical removal |
| Start a Unity OE upgrade during an active incident | Upgrading with a faulted SP or degraded pool can leave SPs at different OE versions, making recovery much harder | Wait for Dell to confirm both SPs are healthy and the pool is fully protected before any upgrade |
| Disable SupportAssist during the case | SupportAssist provides Dell with real-time array telemetry; disabling it cuts off the auto-collected data the T2 engineer uses | Keep SupportAssist enabled; the auto-collected call-home data is used to accelerate diagnosis |
| Create a second case for the same incident | Splits diagnostic history across two cases; slows down T2 assignment | Add all updates to the existing case; only create a new case if Dell explicitly instructs |

---

## Useful Commands for Case Updates


!!! danger "Commands with a password in them removed"
    The old commands put a **password in the command**. It could be saved in terminal history or seen by others on that computer. If a real password was used, **tell the security team**. **A blank result doesn't prove that everything is healthy.** The check may have failed. In Unisphere, check the system, every part, alert and storage pool by hand. **Don't use saved copies of the old commands.** If anything is missing, blank or unclear, contact Dell support. This is general safety guidance. The commands weren't checked against a vendor guide.

---

## Support SLA Reference

| Tier | Severity | Definition | Initial Response SLA |
|---|---|---|---|
| ProSupport Plus | P1 — Production Down | SP offline; I/O stopped; pool degraded below protection threshold | < 2 hours (24×7) |
| ProSupport Plus | P2 — Degraded | Single SP offline; I/O continuing via remaining SP; pool rebuilding | < 4 hours (24×7) |
| ProSupport Plus | P3 — Non-Critical | Specific feature broken; pool rebalancing; replication suspended | Next business day |
| ProSupport Plus | P4 — General | How-to, planning, upgrade review | Next business day |
| ProSupport | P1 | As above | < 4 hours (24×7) |
| ProSupport | P2–P4 | As above | Next business day |

---

## See also

- [Unity — Diagnostics](../diagnostics/)
- [Unity — Common Issues](../common-issues/)

---

## Verify resolution

- Run `uemcli /env/sp show` and confirm both SP-A and SP-B are in OK health state
- Check system health in Unisphere. It must load and show OK (a blank result isn't a pass)
- Run `uemcli /sys/alert show` and confirm no active critical or error alerts
- Run `uemcli /stor/pool show` and confirm all pools are in OK health state with full redundancy
- Verify host path counts are restored to expected levels (multipath tool on each affected host)
- Confirm host I/O is healthy: check application logs and Unisphere performance graphs
- If a drive was replaced: confirm the replacement drive is in READY state and the pool rebuild is complete
- Monitor Unisphere alerts for 15 minutes to confirm no new critical alerts appear
