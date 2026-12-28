---
tags:
  - nsx
  - nsx-4
  - troubleshooting
  - vmware
search:
  boost: 1.5
description: "How to escalate NSX networking issues to Broadcom support: what data to collect, how to generate the NSX support bundle, step-by-step SR submission on the..."
---
# NSX — Escalation

<div class="kb-summary">
How to escalate NSX networking issues to Broadcom support: what data to collect, how to generate the NSX support bundle, step-by-step SR submission on the Broadcom portal, and the escalation path when progress stalls.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>
![NSX — Escalation](../../../../../assets/virtualization-vmware-nsx-troubleshooting-escalation.svg)


---

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
preescalation_selfcheck: "Pre-Escalation Self-Check" {shape: rectangle}
stepbystep_data_collection: "Step-by-Step Data Collection" {shape: rectangle}
how_to_open_the_sr_on_broadcom_suppo: "How to Open the SR on Broadcom Support Portal" {shape: rectangle}
escalation_path: "Escalation Path" {shape: rectangle}
what_not_to_do: "What NOT to Do" {shape: rectangle}
useful_commands_for_case_updates: "Useful Commands for Case Updates" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> preescalation_selfcheck: investigate
symptom -> stepbystep_data_collection: investigate
symptom -> how_to_open_the_sr_on_broadcom_suppo: investigate
symptom -> escalation_path: investigate
symptom -> what_not_to_do: investigate
symptom -> useful_commands_for_case_updates: investigate
preescalation_selfcheck -> resolution
stepbystep_data_collection -> resolution
how_to_open_the_sr_on_broadcom_suppo -> resolution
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

- **Access required:** SSH to each NSX Manager node; NSX Manager API access (admin credentials); Broadcom support account with entitlement to NSX
- **Do this first:** collect all data below before changing anything. Broadcom will ask for the support bundle in their first response
- **Do NOT change DFW rules** while the issue is open — adding or removing rules changes the enforcement state and makes diagnosis harder
- **Do NOT restart NSX Manager** unless Broadcom instructs you to. Restarting a Manager node in a DEGRADED cluster can cause split-brain

---

## Pre-Escalation Self-Check

Run these before opening the SR. Many NSX issues are resolvable without Broadcom.

| Check | What to do | Expected result |
|---|---|---|
| Manager cluster health | NSX Manager UI → System → Overview | All nodes show green |
| Manager cluster | Check in NSX Manager, or sign in securely and run `get cluster status` | Every expected manager is listed and healthy. **A blank result isn't a pass** |
| Transport nodes | NSX Manager UI → Fabric → Nodes → Transport Nodes | All nodes Connected |
| TEP reachability | SSH to ESXi: `vmkping -S vxlan -I vmk10 -d -s 1572 <remote-tep-ip>` | Replies received; use `-s 8972` if the MTU is 9000 |
| BGP sessions | SSH to Edge: `get bgp neighbor summary` | All peers in Established state |
| Alarms | NSX Manager UI → Alarms → Active | Note all CRITICAL alarms |
| NSX-vCenter sync | NSX Manager UI → System → vCenter → Registration status | Status: Connected |
| NSX version | `get version` from Manager CLI or API `/api/v1/node/version` | Matches your change record |

---

## Step-by-Step Data Collection

Run all of these before opening the SR.

### 1. Get the NSX version and build number


!!! danger "Command with a password in it removed"
    The old commands put a **password in the command**. It could be saved in terminal history or seen by others on that computer. If a real password was used, **tell the security team**. They also skipped the certificate check, so a fake server could have captured the password. Use the NSX Manager command line instead, or check in NSX Manager. This is general safety guidance. The commands weren't checked against a vendor guide.

```bash
# Run on an NSX Manager after you sign in securely
get version
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

### 2. Capture the Manager cluster status


!!! danger "Commands with a password in them removed"
    The old commands put a **password in the command**. It could be saved in terminal history or seen by others on that computer. If a real password was used, **tell the security team**. They also skipped the certificate check, so a fake server could have captured the password. **A blank result doesn't prove that everything is healthy.** The check may have failed. The alarm check only showed **critical** alarms. In NSX Manager, check **every** manager, host, Edge node and open alarm. This is general safety guidance. The commands weren't checked against a vendor guide.

```bash
# Run on an NSX Manager after you sign in securely
get cluster status
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

### 3. Generate the NSX support bundle (takes 10–30 minutes)


!!! danger "Support file command removed"
    The old commands put a **password in the command**. It could be saved in terminal history or seen by others on that computer. If a real password was used, **tell the security team**. They also skipped the certificate check, so a fake server could have captured the password. Follow Broadcom support's steps for your version. Ask what's in the support file, get approval, and only use Broadcom's official secure upload. This is general safety guidance. The commands weren't checked against a vendor guide.

### 4. Run Traceflow (for traffic drop or DFW issues)

In NSX Manager UI:

1. Go to **Plan & Troubleshoot** → **Traceflow**.
2. Fill in source VM, destination IP, protocol, and port.
3. Click **Trace**. Wait for results.
4. Click **Export** to download the trace as a JSON or PDF file. Attach this to the SR.

Include in the SR description: source VM, destination, the rule or component that dropped the packet, and what you expected to happen.

### 5. Write the timeline

```text
NSX version: 4.1.2 build 23182604
Manager nodes: nsx-mgr-01, nsx-mgr-02, nsx-mgr-03
vCenter: vcenter-01 (8.0 U2)
Issue first observed: 2026-06-14 14:30 UTC
Last known good state: 2026-06-14 09:00 UTC
Changes in the 24h before the issue:
  - 09:00: NSX 4.1.1 → 4.1.2 upgrade initiated via LCM
  - 14:25: Upgrade task showed FAILED on Edge cluster upgrade
  - 14:30: DFW drops reported on 3 workload VMs
Steps already taken:
  - Verified Manager cluster status: STABLE (Managers OK, Edges failed)
  - Ran Traceflow: packet dropped at DFW rule ID 1234 on host esxi-prod-02
  - Did NOT retry the upgrade or modify DFW rules
Blast radius: 3 VMs in tenant-A segment can no longer reach database segment
```

---

## How to Open the SR on Broadcom Support Portal

1. Go to **support.broadcom.com** and sign in. If you do not have an account: click **Register** and use your company email — entitlement is linked to your Broadcom contract.

2. Click **Open a New Case** in the top navigation.

3. Under **Select Product Family**, choose **VMware NSX**.

4. Under **Product Version**, select your exact NSX version from the drop-down.

5. Under **Request Type**, select **Technical**.

6. Under **Severity**, select:
   - **S1 — Critical**: NSX Manager cluster DEGRADED and you cannot manage networking; DFW drops all production traffic; network is completely down with no workaround
   - **S2 — Major**: A key NSX workflow is failing (upgrade, Edge deployment) but existing VMs retain network connectivity; you have a partial workaround
   - **S3 — Minor**: Single tenant segment affected; non-critical feature degraded; network remains functional for most VMs
   - **S4 — General**: How-to, pre-check, or non-urgent configuration question

7. In the **Summary** field, write one sentence: product + symptom + scope. Example: `NSX 4.1.2 — Edge cluster upgrade failed at 14:25 UTC, DFW dropping traffic for 3 VMs in tenant-A segment`.

8. In the **Description** field, paste:
   - NSX version and build number
   - Manager cluster status API output
   - The timeline from Step 5
   - Traceflow export result (summarise what was dropped and where)
   - Active CRITICAL alarms list
   - What you have already tried

9. Under **Attachments**, upload:
   - The NSX support bundle from Step 3
   - The Traceflow export from Step 4
   - Any screenshots of NSX Manager alarms or cluster status

10. Click **Submit**. You will receive a case number by email immediately.

11. **S1 only:** the case confirmation page shows a regional phone number. Call it immediately and state "Severity 1 — NSX network is down" at the start of the call.

---

## Escalation Path

```text
Step 1 — Open case at support.broadcom.com with NSX support bundle attached
         ↓
Step 2 — T1 support acknowledges and confirms bundle received (typically 30 min–4 hr)
         ↓
Step 3 — If no meaningful progress in 4 hours for S1 or 1 business day for S2:
         → Reply in the case: "Requesting T2 NSX Senior Engineer assignment"
         → State: "Impact: [X] VMs offline / Manager DEGRADED / upgrade failed"
         ↓
Step 4 — T2 NSX SE is assigned; they will schedule a live Zoom/Webex session
         → Have SSH access to NSX Manager and Edge nodes ready for the call
         → Have vSphere Client and NSX Manager UI open
         ↓
Step 5 — If T2 cannot resolve and issue requires code-level investigation:
         → T2 escalates to T3 (NSX engineering) — you do not need to initiate this
         ↓
Step 6 — For complete network outage, data loss risk, or 24h+ with no resolution:
         → Request a Critical Situation (CritSit) engagement
         → Add to case: "Requesting CritSit — [reason: network down / 24h no progress]"
         → CritSit brings dedicated team lead + exec visibility
```

---

## What NOT to Do

| Do NOT do this | Why | What to do instead |
|---|---|---|
| Restart NSX Manager service | Can cause split-brain in the Manager cluster if nodes are mid-sync | Only restart if explicitly instructed by Broadcom GSS |
| Reboot Edge nodes | Causes BGP session drops and traffic loss across all tenants using that Edge | Have GSS assess which Edge is safe to reboot first |
| Add or delete DFW rules mid-incident | Changes enforcement state; makes Traceflow results unreliable | Freeze all firewall policy changes until resolution |
| Retry a failed NSX upgrade | Can leave Managers and Edges at mixed versions; harder to recover | Wait for GSS to confirm the upgrade is safe to retry |
| Delete and re-add a Transport Node | Loses all TEP and host prep configuration | Document the node state and escalate |
| Resolve alarms manually without root cause | Masking the alarm does not fix the underlying issue | Leave alarms active for GSS to use in diagnosis |

---

## Useful Commands for Case Updates

These outputs show Broadcom the current state. **Check them for secrets first**, then share them using the secure upload.


!!! danger "Commands with a password in them removed"
    The old commands put a **password in the command**. It could be saved in terminal history or seen by others on that computer. If a real password was used, **tell the security team**. They also skipped the certificate check, so a fake server could have captured the password. **A blank result doesn't prove that everything is healthy.** The check may have failed. In NSX Manager, check **every** manager, host, Edge node, alarm and Tier-0 gateway. This is general safety guidance. The commands weren't checked against a vendor guide.

```bash
# Run on an NSX Manager after you sign in securely
get cluster status
get managers
get services
get transport-nodes status
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

```bash
# Run on each Edge node after you sign in securely
get version
get services
get bgp neighbor summary
get edge-cluster status
get interfaces
get bfd-sessions
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

---

## Support Portal and SLA Reference

| Severity | Definition | Initial Response SLA |
|---|---|---|
| S1 — Critical | Network down; Manager DEGRADED; data at risk; no workaround | 30 minutes (24×7) |
| S2 — Major | Upgrade failed; key feature broken; VMs still connected | 4 hours |
| S3 — Minor | Single segment issue; non-critical feature degraded | 1 business day |
| S4 — General | How-to, pre-check, documentation question | 2 business days |

---

## See also

- [NSX — Diagnostics](../diagnostics/)
- [NSX — Common Issues](../common-issues/)

---

## Verify resolution

- NSX Manager UI → System → Overview shows all Manager nodes green and cluster status STABLE
- All Transport Nodes show Connected in Fabric → Nodes
- Run Traceflow for the same source/destination that was failing — confirm packet reaches destination
- BGP sessions restored: SSH to Edge → `get bgp neighbor summary` → all peers Established
- In NSX Manager, check **every** open alarm, not just the critical ones. **A blank result or failed check isn't a pass**
- Monitor NSX Manager Alarms page for 15 minutes and confirm no new alerts
