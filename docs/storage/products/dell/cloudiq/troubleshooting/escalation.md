---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "CloudIQ support escalation: how to collect the SCG log bundle and API traces, open a Dell support case, set severity, and follow the escalation path for..."
---
# CloudIQ — Escalation

<div class="kb-summary">
CloudIQ support escalation: how to collect the SCG log bundle and API traces, open a Dell support case, set severity, and follow the escalation path for CloudIQ data gaps, connectivity failures, and SaaS platform incidents.

*Applies to: CloudIQ*
</div>
![CloudIQ — Escalation](../../../../../assets/storage-dell-cloudiq-troubleshooting-escalation.svg)




```d2
direction: down

symptom: Identify Symptom {shape: diamond}
severity_levels: "Severity Levels" {shape: rectangle}
preescalation_triage_checklist: "Pre-Escalation Triage Checklist" {shape: rectangle}
stepbystep_data_collection: "Step-by-Step Data Collection" {shape: rectangle}
how_to_open_a_dell_support_case: "How to Open a Dell Support Case" {shape: rectangle}
escalation_path: "Escalation Path" {shape: rectangle}
what_not_to_do: "What NOT to Do" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> severity_levels: investigate
symptom -> preescalation_triage_checklist: investigate
symptom -> stepbystep_data_collection: investigate
symptom -> how_to_open_a_dell_support_case: investigate
symptom -> escalation_path: investigate
symptom -> what_not_to_do: investigate
severity_levels -> resolution
preescalation_triage_checklist -> resolution
stepbystep_data_collection -> resolution
how_to_open_a_dell_support_case -> resolution
escalation_path -> resolution
what_not_to_do -> resolution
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

- **Access:** Storage admin credentials on affected arrays; the CloudIQ Admin role (Admin menu, including the Audit Log); Dell support portal account with entitlement to the affected systems
- **Gather first:** affected system name and serial number, time window of the data gap or error, and whether SCG shows connectivity to the affected array
- **Status check:** check the Dell support portal status page before escalating — CloudIQ SaaS maintenance windows are announced there
- **Scope:** confirm whether the issue affects one system, all systems in the org, or the CloudIQ platform globally (check other tenants if you have access)

---

## Severity Levels

| Priority | Condition | Response Time | Coverage |
|---|---|---|---|
| P1 | CloudIQ completely unavailable; unable to monitor any production systems | 2 hours | 24×7×365 |
| P2 | Degraded CloudIQ functionality: partial data, delayed alerts, missing metrics | 4 hours | 24×7×365 |
| P3 | Non-critical issue: UI display error, API edge case, one system missing data | Next business day | Business hours |
| P4 | General question or enhancement request | Next business day | Business hours |

## Pre-Escalation Triage Checklist

| Check | Where | Expected |
|---|---|---|
| CloudIQ UI accessible | Browse to `cloudiq.dell.com` | Dashboard loads |
| SCG service running | SCG web UI → Status | Service: Running |
| SCG connected to CloudIQ | SCG web UI → Connectivity | Connection status: Connected |
| Array registered in CloudIQ | **Monitor > Infrastructure** | Affected system appears in list |
| SCG connectivity to array | SCG web UI → Managed Systems | Array shows last contact < 5 min |
| SCG disk space | SCG appliance: `df -h` | Root volume < 80% full |
| SCG version current | SCG web UI → About | Version within last 2 releases |
| API accessible | A token request and one GET from Dell's API reference (https://developer.dell.com/apis/products/analytics/cloudiq) succeed | HTTP 200 |

---

## Step-by-Step Data Collection

### 1. Collect SCG version and connectivity info

```bash
# SSH to SCG appliance (or access SCG console)
ssh admin@<scg-hostname>

# Check SCG version
scg version

# Check SCG service status
scg status

# Test connectivity to CloudIQ
scg connectivity test

# Test connectivity to a specific managed array
scg system connectivity --system-id <system-serial-number>
```

### 2. Collect SCG log bundle

```bash
# From the SCG CLI:
scg logs collect --output /tmp/scg-logs-$(date +%F).zip

# Alternative: from the SCG web UI
# Navigate to: Admin → Support → Collect Support Bundle
# Download the resulting ZIP file

# The logs bundle contains:
#   - SCG application logs from /var/log/dsagw/
#   - Connectivity test results
#   - System registration details
#   - Error trace for the last 48 hours
```

### 3. Collect application logs manually (if scg logs collect fails)

```bash
# Application logs directory
ls -lt /var/log/dsagw/ | head -10
tar czf /tmp/scg-applogs-$(date +%F).tar.gz /var/log/dsagw/*.log /var/log/dsagw/*.log.*

# Check for specific error patterns
grep -i "error\|exception\|connection refused\|timeout" /var/log/dsagw/application.log | tail -100

# Check system registration
scg system list
scg system status --system-id <system-serial-number>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `scg: command not found` | Verify the scg CLI tool is installed and in PATH by running `which scg`, or reinstall Secure Connect Gateway and open a new shell. |

### 4. Collect CloudIQ API diagnostics

The REST API is **read-only**: it reads inventory, configuration, performance and capacity data. It uses OAuth2. A user with the DevOps role creates an API key on the **Integrations** page (Admin menu) and selects **View Key** to get the Client ID and Client Secret. These are exchanged for an access token that lasts one hour; the client credentials last one year (Dell white paper H15691). Store the secret in a vault, not in scripts.

The endpoint paths and fields that were here aren't in Dell's documents used for this page. Take them from Dell's API reference: https://developer.dell.com/apis/products/analytics/cloudiq.

### 5. Write the timeline

```text
CloudIQ Org: mycompany (Org ID: found in Settings > Organization)
Affected system: PowerStore-1000T SN: CKM00xxxxxxxx
SCG version: 5.18.0.1
SCG hostname: scg01.corp.local

Issue first observed: 2026-06-15 08:00 UTC
Last data seen in CloudIQ: 2026-06-14 20:00 UTC

Error observed:
  - CloudIQ dashboard shows system offline for 12 hours
  - SCG connectivity test: PASS to CloudIQ; FAIL to PowerStore-1000T
  - SCG log: "Connection timeout to 10.10.10.50 (PowerStore Management IP)"

Steps already taken:
  - Verified SCG service is running
  - Confirmed PowerStore Management IP is reachable from SCG host (ping OK)
  - Ran scg connectivity test — shows timeout at HTTPS handshake stage

Changes in prior 24h:
  - TLS certificate on PowerStore management interface was rotated

Blast radius:
  - PowerStore metrics unavailable in CloudIQ for 12 hours
  - Capacity and performance alerts not firing for this system
```

---

## How to Open a Dell Support Case

1. Go to **support.dell.com** and sign in with your Dell account (linked to your ProSupport contract).

2. Click **Create Service Request** or **Start Support Request**.

3. Under **Product**, search for and select the storage system in question (or select CloudIQ directly if the issue is platform-wide).

4. Under **Category**, select **CloudIQ / Data Connectivity** or **Monitoring and Analytics**.

5. Under **Priority**, select:
   - **P1**: CloudIQ completely down; all systems unmonitored; production SLA at risk
   - **P2**: Degraded CloudIQ; missing data for one or more systems; alert delays
   - **P3**: Non-critical display or API issue; one system missing data
   - **P4**: General question

6. In the **Summary** field: `CloudIQ — PowerStore SN CKM00xxx data not appearing since 2026-06-14 20:00 UTC — SCG connectivity test failing`.

7. In the **Description**, paste:
   - SCG version and hostname
   - Affected system name, type, and serial number
   - CloudIQ Org ID (Settings → Organization)
   - Timeline (from step 5 above)
   - Output of `scg connectivity test`
   - What you have already checked

8. Upload attachments:
   - `scg-logs-<date>.zip` — full SCG log bundle
   - `cloudiq-systems.json` — API response with system status
   - Browser console export (if UI issue)
   - `scg-applogs-<date>.tar.gz` (if bundle collection failed)

9. Click **Submit**. Case number arrives by email.

---

## Escalation Path

![CloudIQ — Escalation — Diagram](../../../../../assets/storage-dell-cloudiq-troubleshooting-escalation-diagram.svg)

---

## What NOT to Do

| Do NOT do this | Why | What to do instead |
|---|---|---|
| Delete and re-register the SCG appliance to fix connectivity | Loses SCG configuration, system registrations, and historical data | Fix the connectivity issue (certificate, proxy, firewall); re-register only as a last resort with Dell guidance |
| Restart SCG services during active data collection | Interrupts the log bundle collection and loses in-memory error state | Stop `scg logs collect` first; restart services; then collect a new log bundle after restart |
| Update the SCG version during an active P1 incident | SCG updates can change connectivity parameters and mask the original cause | Complete the incident first; schedule SCG update during a maintenance window |
| Remove and re-add the affected storage system from CloudIQ | Deletes historical data for the system in CloudIQ (irreversible) | Leave the system registered; fix the ingest issue through Dell support |

---

## Useful Commands for Case Updates

```bash
# These reachability checks use the system's trusted CAs. For a server with an internal CA, add --cacert <ca-file>. Never skip the check with -k
# Quick state snapshot for case updates
scg version
scg status
scg connectivity test
scg system list | grep -E "System Name|Status|Last Contact"

# Check SCG disk space (low disk causes log collection failures)
df -h /var/log

# Count recent errors in SCG application log
grep -c "ERROR" /var/log/dsagw/application.log

# Show last 50 errors in SCG log
grep "ERROR" /var/log/dsagw/application.log | tail -50
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

---

## Verify resolution

- Confirm `scg connectivity test` passes for the previously affected system
- Verify the system appears in CloudIQ dashboard with a last-seen timestamp within the last 5 minutes
- Check CloudIQ health score and capacity metrics are populating for the affected system
- Monitor for 30 minutes to confirm data continues to arrive (metrics update every 5–15 minutes)
- Confirm alerts are firing correctly for the recovered system (test by temporarily reducing a threshold)

---

## See also

- [CloudIQ — Diagnostics](../diagnostics/)
- [CloudIQ — Common Issues](../common-issues/)
