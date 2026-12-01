---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "How to escalate Dell RecoverPoint (RP4VM) replication issues to Dell Technologies support: what data to collect, how to collect RPA support bundles..."
---
# RecoverPoint — Escalation

<div class="kb-summary">
How to escalate Dell RecoverPoint (RP4VM) replication issues to Dell Technologies support: what data to collect, how to collect RPA support bundles, step-by-step case creation on dell.com/support, and the escalation path when progress stalls.

*Applies to: RecoverPoint for Virtual Machines (RP4VM) 5.x / 6.x*
</div>
![RecoverPoint — Escalation](../../../../../assets/storage-dell-recoverpoint-troubleshooting-escalation.svg)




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

- **Access required:** SSH to each RPA appliance (admin user); RecoverPoint management console access (Unisphere for RecoverPoint or the standalone RP management console); Dell support account at dell.com/support linked to the RPA cluster serial number
- **Both sites required:** RecoverPoint issues almost always require RPA bundles from both Site A and Site B — collect and upload bundles from all RPA appliances at both sites
- **Do NOT fail over** a consistency group without Dell confirmation — an incorrect failover can break the replication relationship, and if the source data was not yet fully journaled at the target, the failover image may be incomplete
- **Do NOT delete journal volumes** — the journal is the only record of all writes since the last baseline; deleting it makes point-in-time recovery impossible

---

## Pre-Escalation Self-Check

Run these before opening the case.

| Check | Command / Location | Expected result |
|---|---|---|
| RP version (Site A) | SSH to RPA-A: `get system_info` or RP UI → About | Note full version string |
| RP version (Site B) | SSH to RPA-B: `get system_info` | Both sites same version |
| CG state | RP Management Console → Consistency Groups | All CGs in Active Replicating state |
| Replication lag | RP Console → CG → Copy status → Lag | Below RPO target |
| Journal fill level | RP Console → CG → Journal → Journal utilization | Below 80% |
| RPA health | RP Console → Infrastructure | All RPAs Online |
| Link state | RP Console → Infrastructure → Links | WAN links Connected |
| Journal volume accessible | Storage array hosting journal LUNs | All journal LUNs presented and accessible |

---

## Step-by-Step Data Collection

### 1. Get the RP version and cluster serial numbers

```bash
# SSH to each RPA as admin
ssh admin@<rpa-site-a-ip>

# System information (version, serial)
get system_info

# RP cluster serial number (used to open the support case)
get cluster_info
```


```text title="Expected output"
admin@rpa-site-a-ip's password: 
Welcome to Dell RecoverPoint Appliance (RPA)
RPA CLI v5.4.2.1 Build 8847

rpa> get system_info
System Information
==================
Appliance Model: RecoverPoint X200
Serial Number: RP-X200-A7K9M2Q1
Firmware Version: 5.4.2.1
Build Number: 8847
Uptime: 45 days, 3 hours, 22 minutes
System Status: Healthy
Management IP: 192.168.1.45
Cluster Role: Primary

rpa> get cluster_info
Cluster Information
===================
Cluster Serial: RP-CLUSTER-5A9F2E1B4C7D
Cluster Name: prod-rp-cluster-01
Cluster Status: Connected
Number of RPAs: 3
RPA Members:
  - rpa-site-a (192.168.1.45) - Primary
  - rpa-site-b (192.168.1.46) - Secondary
  - rpa-site-c (192.168.1.47) - Secondary
Replication Status: Active
Last Sync: 2024-01-15 14:32:18 UTC

rpa> exit
Connection closed.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Connection refused` | Verify the RPA IP address is correct and the management interface is reachable with `ping <rpa-site-a-ip>`. |
    | `Authentication failed for user 'admin'` | Confirm the admin password is correct and the account has not been locked after failed login attempts. |
    | `Command 'get cluster_info' not recognized` | Ensure you are connected to an RPA CLI session (not a shell prompt) and the RecoverPoint version supports this command. |
Collect from every RPA at both Site A and Site B. The version and serial must match (or a version mismatch may itself be the issue).

### 2. Capture consistency group state and lag

In the RecoverPoint Management Console:
1. Navigate to **Protect** → **Consistency Groups**.
2. For each affected CG, note:
   - State (Active Replicating / Paused / Error)
   - Replication lag (in seconds or minutes)
   - Journal utilization percentage
   - Last consistent image timestamp
3. Take a screenshot or export the CG state table.

```bash
# From RPA CLI — show all CG names and states
get cg_state
```


```text title="Expected output"
CG Name                          State              RPA ID
========================================================================
Production-DB-CG                 ACTIVE             RPA-001
Backup-Exchange-CG               ACTIVE             RPA-002
Dev-Test-CG                      PAUSED             RPA-003
Archive-Legacy-CG                FAILED             RPA-001
Replication-Standby-CG           ACTIVE             RPA-004
...
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: RPA connection failed — unable to reach management interface` | Verify RPA management IP is reachable and SSH/CLI service is running with `ping <rpa-mgmt-ip>` and check firewall rules. |
    | `Error: Invalid command 'get cg_state' — command not recognized` | Ensure you are connected to the RPA CLI console; exit and reconnect with `connect_rpa <rpa-ip>` or verify RPA firmware version supports this command. |
### 3. Check journal fill level and link state

```bash
# SSH to RPA

# Journal state per CG
get journal_state

# WAN link state between sites
get link_status

# RPA cluster health
get rpa_state
```


```text title="Expected output"
RecoverPoint CLI> get journal_state
Consistency Group: Production_DB
  Journal State: Active
  Journal Usage: 67%
  Splitter Mode: Synchronous
  
Consistency Group: Exchange_Tier1
  Journal State: Active
  Journal Usage: 43%
  Splitter Mode: Asynchronous
  
Consistency Group: VMware_Cluster
  Journal State: Paused
  Journal Usage: 89%
  Splitter Mode: Synchronous

RecoverPoint CLI> get link_status
Site: Chicago (Local)
  WAN Link Status: Up
  Bandwidth: 1000 Mbps
  Latency: 12ms
  Packet Loss: 0%

Site: Dallas (Remote)
  WAN Link Status: Up
  Bandwidth: 1000 Mbps
  Latency: 34ms
  Packet Loss: 0.02%

RecoverPoint CLI> get rpa_state
RPA Cluster Status: Healthy
  Node 1 (rpa-chi-01): Online
  Node 2 (rpa-chi-02): Online
  Node 3 (rpa-dal-01): Online
Cluster Mode: Active-Active
Last Heartbeat: 2 seconds ago
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to connect to RPA at <ip_address>. Connection refused.` | Verify RPA IP address is correct and SSH connectivity exists; check firewall rules and RPA service status with `systemctl status recoverpoint`. |
    | `Error: Authentication failed for user 'admin'. Permission denied.` | Confirm SSH credentials are correct and the user account has CLI access privileges; reset password via RPA web UI if needed. |
    | `Error: Command 'get journal_state' not recognized.` | Ensure you are in the correct RecoverPoint CLI context; exit and re-authenticate with `connect <rpa_ip>` to establish proper session state. |
### 4. Collect RPA support bundles from all appliances

```bash
# SSH to each RPA (run on every RPA at both Site A and Site B)
ssh admin@<rpa-ip>

# Generate the support bundle
get support_bundle

# The bundle is saved locally on the RPA; download via SFTP
# sftp admin@<rpa-ip>
# get support_bundle_*.tar
```


```text title="Expected output"
admin@<rpa-ip>'s password: 
Welcome to RecoverPoint Appliance (RPA)
RPA Hostname: rpa-site-a-01.corp.local
RPA IP Address: 192.168.10.45
System Version: 8.4.2.1 (Build 12847)
Last Login: Mon Jan 15 10:22:33 UTC 2024

RPA> get support_bundle
Generating support bundle...
Collecting system logs...
Collecting configuration data...
Collecting replication statistics...
Bundle generation completed successfully.
Support bundle saved as: support_bundle_20240115_102456.tar (2.3 GB)
RPA> exit
Connection closed.

sftp> get support_bundle_20240115_102456.tar
Fetching /home/admin/support_bundle_20240115_102456.tar to support_bundle_20240115_102456.tar
/home/admin/support_bundle_20240115_102456.tar          100% 2471M   8.2MB/s   05:02
sftp> bye
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Permission denied (publickey,password).` | Verify the admin account credentials and ensure SSH access is enabled on the RPA; check firewall rules if connecting remotely. |
    | `support_bundle_*.tar: No such file or directory` | Run `get support_bundle` command on the RPA first to generate the bundle before attempting to download it via SFTP. |
Collect one bundle from each RPA appliance. For a 2-site setup with 2 RPAs per site: 4 bundles total.

### 5. Write the timeline

```text
RP version: Site A = 6.0.1.3 SP1, Site B = 6.0.1.3 SP1 (same version — good)
RPA cluster: Site A (rpa-a1, rpa-a2), Site B (rpa-b1, rpa-b2)
Cluster serial: XXXXXXXX (Site A), XXXXXXXX (Site B)
CGs: 12 consistency groups protecting 48 VMs (SAP HANA, Oracle 19c, SQL Server)
Replication type: CDP (Continuous Data Protection)
Issue first observed: 2026-06-15 08:00 UTC
Last confirmed healthy: 2026-06-15 06:00 UTC
Changes in 24h before the issue:
  - 06:00: Journal volumes on storage array expanded (added 2 TB to CG-ORACLE journal)
  - 08:00: RP Console: CG-ORACLE shows state "Paused — journal full (102%)"
  - 08:05: CG-SAP and CG-SQL also pause as journal capacity fills
  - 08:10: WAN link between sites shows "Reduced bandwidth (saturation event)"
Steps already taken:
  - Did NOT fail over any CG
  - Did NOT delete journal data
  - Journal volumes confirmed accessible on storage array; utilization 102% on CG-ORACLE
Blast radius: 12 CGs paused; replication stopped; RPO growing; DR images stale since 06:00 UTC
```

---

## How to Open the Case on dell.com/support

1. Go to **dell.com/support** and sign in with your Dell account.

2. Click **My Cases** → **Create New Case**.

3. Under **Product**, select **Dell RecoverPoint** or **Dell RecoverPoint for Virtual Machines (RP4VM)**. Enter the RPA cluster serial number from Step 1.

4. Under **Severity**, select:
   - **Severity 1 — Production Down**: All CGs for a critical workload are paused and journal data is being lost; a failover is required to activate DR but the CG cannot be enabled at the recovery site; data loss is imminent; no workaround
   - **Severity 2 — Degraded**: Replication lag is growing and approaching RPO violation; journal fill level above 80% and still growing; CG is active but in a degraded state; workaround is partial
   - **Severity 3 — Non-Critical**: A single CG is paused but others are healthy; replication is active at degraded performance; image access is available for DR testing; workaround exists
   - **Severity 4 — General**: How-to, upgrade planning, compatibility question, CG design review

5. In the **Summary** field: symptom + scope. Example: `RecoverPoint 6.0.1.3 — CG-ORACLE paused (journal full 102%), 12 CGs stopped, DR images stale since 06:00 UTC`.

6. In the **Description** field, paste:
   - RP versions at both sites from Step 1
   - CG states and lag from Step 2
   - Journal fill levels and link state from Step 3
   - The timeline from Step 5

7. Under **Attachments**, upload:
   - RPA support bundles from all appliances at both sites (Step 4)

8. Click **Submit**. You receive a case number immediately.

9. **Severity 1 only:** call Dell support after submission:
    - North America: +1 800 945 3355 (24×7 for production-down)
    - State "Severity 1 — RecoverPoint all CGs paused, DR images stale, data loss risk, case XXXXXXXX" at the start of the call.

---

## Escalation Path

![RecoverPoint — Escalation — Diagram](../../../../../assets/storage-dell-recoverpoint-troubleshooting-escalation-diagram.svg)

---

## What NOT to Do

| Do NOT do this | Why | What to do instead |
|---|---|---|
| Fail over a CG without Dell confirmation when the CG is in an error state | Failing over from an error state may activate an incomplete or inconsistent image; if the last consistent journal point is hours old, the application may start with corrupted data | Let Dell confirm what the last valid consistent image is before any failover |
| Delete journal volumes to free space | The journal is the only record of all writes; deleting it makes all point-in-time images between the baseline and now inaccessible | Expand the journal volumes on the storage array; engage Dell to assess whether journal trimming is safe |
| Pause and resume CGs without Dell guidance during a journal full event | Pausing a CG mid-write can leave the journal in an inconsistent commit state; resuming on a partially committed journal may produce corrupted images | Let Dell direct the exact pause/resume sequence to ensure journal consistency is maintained |
| Upgrade RecoverPoint mid-incident | An upgrade on an RPA cluster with paused CGs can leave appliances at mixed versions and make CG activation impossible | Resolve the CG pause and confirm the RP cluster is fully healthy before any upgrade |
| Access image (image access mode) on a journal that is still filling | Accessing a journal image while the journal is full can lock the image access state and make the CG unavailable for additional writes | Wait until journal capacity is resolved before initiating image access |
| Remove and re-add a splitter without Dell direction | Removing the splitter disconnects the host from the RPA; on reconnect, the CG must do a full baseline sync that may take hours or days for large VMs | Only remove/re-add splitters with Dell's documented procedure for splitter maintenance |

---

## Useful Commands for Case Updates

```bash
# SSH to each RPA — check for secrets first, then use the secure upload

# RPA version and cluster info
get system_info
get cluster_info

# CG states
get cg_state

# Journal fill levels
get journal_state

# WAN link state
get link_status

# RPA health
get rpa_state
```


```text title="Expected output"
system_info:
  version: 4.4.2.1234
  build: 20231015-1847
  serial: RPA-7X8K9M2N
  uptime: 89 days 14:32:15

cluster_info:
  cluster_id: 5a3c8f2e-91b4-4d7c-a2e1-6f9d3c1b5a8e
  cluster_name: prod-rpa-cluster-01
  nodes: 3
  status: HEALTHY

cg_state:
  CG_PROD_DB: ACTIVE
  CG_PROD_APP: ACTIVE
  CG_DEV_TEST: PAUSED
  CG_ARCHIVE: IDLE

journal_state:
  journal_0: 67% full
  journal_1: 54% full
  journal_2: 89% full (WARNING)
  journal_3: 42% full

link_status:
  wan_link_primary: UP (1.2 Gbps)
  wan_link_secondary: UP (1.2 Gbps)
  latency_ms: 12.4

rpa_state:
  rpa_node_1: HEALTHY
  rpa_node_2: HEALTHY
  rpa_node_3: DEGRADED (disk_usage: 94%)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `command not found: get` | Verify you are connected to the RPA CLI console via SSH and have proper shell access; use `ssh admin@<rpa-ip>` if needed. |
    | `journal_2: 89% full (WARNING)` | Initiate an immediate journal consistency check and consider expanding journal capacity or reducing RPO to prevent journal overflow. |
    | `rpa_node_3: DEGRADED (disk_usage: 94%)` | Check `/var/log` and `/var/cache` for oversized files and purge old logs, or add storage capacity to the affected node. |
---

## Support SLA Reference

| Tier | Severity | Definition | Initial Response SLA |
|---|---|---|---|
| ProSupport Plus | P1 — Production Down | All CGs paused; DR images stale; data loss imminent; failover blocked | < 2 hours (24×7) |
| ProSupport Plus | P2 — Degraded | Lag growing; journal filling; CG active but RPO at risk | < 4 hours (24×7) |
| ProSupport Plus | P3 — Non-Critical | Single CG paused; others healthy; workaround available | Next business day |
| ProSupport Plus | P4 — General | How-to, design review, upgrade planning | Next business day |
| ProSupport | P1 | As above | < 4 hours (24×7) |

---

## See also

- [RecoverPoint — Diagnostics](../diagnostics/)
- [RecoverPoint — Common Issues](../common-issues/)

---

## Verify resolution

- RecoverPoint Management Console: all CGs show Active Replicating state
- Replication lag for each CG is below the RPO target (typically < 30 seconds for CDP)
- Journal utilization is below 80% for all CGs
- WAN links between Site A and Site B show Connected with normal bandwidth utilization
- Run `get cg_state` on each RPA and confirm all CGs show Active
- Run `get journal_state` and confirm journal fill levels are decreasing or stable below threshold
- Create a test bookmark in the RP console and confirm image access works for a non-production CG
- Monitor CG state and lag for 15 minutes to confirm no CGs pause again
