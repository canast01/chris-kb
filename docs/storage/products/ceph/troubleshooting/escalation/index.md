---
tags:
  - ceph
  - troubleshooting
search:
  boost: 1.5
description: "Ceph support escalation: Red Hat Ceph Storage support case process, community resources, severity levels, required diagnostic data, must-gather for..."
---
# Ceph — Escalation

<div class="kb-summary">
Ceph support escalation: Red Hat Ceph Storage support case process, community resources, severity levels, required diagnostic data, must-gather for ODF/OpenShift, and sanitisation before sharing logs.

*Applies to: Ceph Reef / Squid*
</div>

```d2
direction: right

A: "Gather diagnostics\nsos report + ceph -s + crash ls" {shape: rectangle}
B: "Check Red Hat KCS\naccess.redhat.com/solutions" {shape: rectangle}
E: "Open RHCS support case\naccess.redhat.com" {shape: rectangle}
F: "Red Hat L2/L3 review\nCeph engineering if needed" {shape: rectangle}
D: "Apply fix\nverify cluster health" {shape: rectangle}
H: "File upstream issue\ntracker.ceph.com" {shape: rectangle}
I: "Config / fix applied\ncase resolved" {shape: rectangle}

A -> B
E -> F
```

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "On-Call Engineer" as ENG
participant "Ceph\nSystem" as SYS
participant "Vendor Support" as SUP

ENG -> SYS: Escalation Severity Table
SYS --> ENG: Output
ENG -> SYS: Red Hat Ceph Storage (RHCS) Support
SYS --> ENG: Output
ENG -> SYS: Must-Gather for ODF / OpenShift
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

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

## Escalation Severity Table

| Severity | Definition | SLA | Action |
|---|---|---|---|
| Sev 1 | Cluster not writable or data loss imminent | 1 hour (24×7) | Phone + case immediately |
| Sev 2 | Degraded performance, OSD failures, no data loss | 4 business hours | Open case + attach bundle |
| Sev 3 | HEALTH_WARN, minor issues, workaround available | 1 business day | Online case |
| Sev 4 | General question or planning guidance | 2 business days | Online case |

## Red Hat Ceph Storage (RHCS) Support

**Support portal**: access.redhat.com → Create Case

Set severity based on the impact table above. For Sev 1, call the Red Hat support phone number displayed on access.redhat.com immediately after opening the case.

### Required information

```bash
# Gather all of the following before opening the case:

# 1. RHCS version
ceph version
ceph versions       # all daemon versions (useful if mixed during upgrade)

# 2. Cluster health snapshot
ceph -s > /tmp/ceph-status.txt
ceph health detail >> /tmp/ceph-status.txt
ceph osd tree >> /tmp/ceph-status.txt
ceph pg dump_stuck >> /tmp/ceph-status.txt
ceph config dump >> /tmp/ceph-status.txt
ceph crash ls >> /tmp/ceph-status.txt

# 3. Crash dumps
ceph crash info $(ceph crash ls | awk '{print $1}') > /tmp/crash-dumps.txt

# 4. Affected daemon logs (last 2000 lines per daemon)
# Run these on the server where the daemon runs
cephadm logs --name osd.5 -- -n 2000 > /tmp/osd5.log
cephadm logs --name mon.<name> -- -n 2000 > /tmp/mon.log

# 5. sos reports from ALL MON hosts and affected OSD hosts
sos report -e ceph -k ceph.all=true --batch --label ceph

# Compress everything for upload
tar czf ceph-case-data-$(date +%F).tar.gz /tmp/ceph-*.txt /tmp/osd*.log /tmp/mon.log
```

## Must-Gather for ODF / OpenShift

If running Ceph via OpenShift Data Foundation (ODF), use must-gather instead of (or in addition to) sos report:

```bash
oc adm must-gather \
  --image=registry.redhat.io/odf4/odf-must-gather-rhel9
# Output: must-gather.local.<timestamp>/ directory
# Includes: ODF operator logs, Rook-Ceph logs, Ceph health, PVC/PV state, storage class info
```

## Escalation Path (Step-by-Step)

```text
1. Open case at access.redhat.com (RHCS subscription required)
   - Set severity based on impact table above
   - Attach ceph-case-data bundle + sos reports
   - Provide: Ceph version, cluster size (#nodes, #OSDs), symptoms, timeline

2. For Sev 1: call Red Hat support immediately after opening case
   - Phone number displayed on access.redhat.com

3. If no progress in 2–4 hours on Sev 1: request case escalation
   - Ask CEE (Customer Engagement Engineer) to escalate to the Ceph engineering team

4. If TAM assigned: contact TAM directly for critical situations

Community Ceph (upstream, no support contract):
  - ceph-users mailing list:  ceph-users@ceph.io
  - IRC:                      #ceph on OFTC
  - Slack:                    ceph.io/slack
  - GitHub (bugs):            https://github.com/ceph/ceph/issues
  - Forum:                    https://forum.ceph.io
  - Upstream tracker:         tracker.ceph.com
```

## Upstream Bug Filing

When filing a bug at tracker.ceph.com:

- Include `ceph versions` output
- State cluster size: number of nodes, total OSDs, total capacity
- Include exact reproduction steps
- Attach sanitised logs (see below)
- Reference the Red Hat case number if one exists

## Sanitise Before Sharing

Remove auth keys and secrets from all log output before uploading to support portals or public trackers.

```bash
# Check sos report for secrets before sharing
grep -ri "password\|secret\|key\|token" /var/tmp/sosreport*/

# Remove or redact keyring content from log files
sed -i 's/key = .*/key = [REDACTED]/g' /tmp/ceph-status.txt

# Use --mask option in newer sos versions to auto-redact
sos report -e ceph -k ceph.all=true --mask

# Check exported ceph config for sensitive values
ceph config dump | grep -E "pass|secret|key|token"

# Never share client.admin keyring content in support cases
# Strip key lines from any keyring file before attaching
grep -v "^[[:space:]]*key" /etc/ceph/ceph.client.admin.keyring
```

## Emergency Recovery Commands

!!! danger "Keep every monitor's data"
    If most monitors are down, normal `ceph` commands won't work. **Don't delete or rebuild
    a monitor.** Back up each monitor's data first, and get expert help if you can.

1. Check the power, network, disk space and clocks on **every** monitor host.
2. Check each monitor's status and logs on its own host. With cephadm, run `cephadm ls` to find its service name, then `cephadm logs --name mon.<id>`.
3. Try to bring the existing monitors back first. **Most of them must be running** for the cluster to work.
4. If you can't, follow [Removing Monitors from an Unhealthy Cluster](https://docs.ceph.com/en/latest/rados/operations/add-or-rm-mons/). You must stop **all** monitors, then edit a copy of the monitor map taken from a surviving one. Those commands are for package installs, so ask for help if you use cephadm.
5. If every monitor's data is lost, see [Troubleshooting Monitors](https://docs.ceph.com/en/latest/rados/troubleshooting/troubleshooting-mon/). **Stop and get expert help.**

Don't use `ceph osd set pause` just to investigate. It **stops all client reads and writes**.

## Pre-Case Self-Service Checklist

Before opening a support case, check the Red Hat Knowledge Base for known solutions:

```text
1. Go to access.redhat.com/search
2. Search for the exact HEALTH code: e.g. "OSD_FULL" or "PG_INACTIVE"
3. Filter by product: Red Hat Ceph Storage
4. Check top solutions — most common issues have a KCS article

Common KCS articles:
  - "How to recover from a full Ceph cluster"
  - "Ceph MON quorum lost recovery steps"
  - "AUTH_INSECURE_GLOBAL_ID_RECLAIM explained and remediation"
  - "Clock skew between Ceph Monitor nodes"
```

## Ceph Version and Support Lifecycle

Check the RHCS support lifecycle before opening a case — running an end-of-life version may limit support options.

```bash
# Check running version
ceph version

# List all daemon versions (important during rolling upgrades)
ceph versions

# RHCS support lifecycle:
# Red Hat Ceph Storage: check the dates for your exact version at access.redhat.com
```


```text title="Expected output"
Output varies. See: https://docs.ceph.com/en/latest/rados/operations/monitoring/
```

## Information to Include in Every Case

When filing any Ceph support case, always include the following regardless of severity. Missing information adds round-trip delay.

| Required item | How to collect |
|---|---|
| RHCS version | `ceph version` |
| All daemon versions | `ceph versions` |
| Cluster health output | `ceph -s && ceph health detail` |
| OSD tree | `ceph osd tree` |
| PG dump (stuck PGs) | `ceph pg dump_stuck` |
| Cluster config | `ceph config dump` |
| Timeline of events | Manual: when did the issue start, what changed |
| sos reports | `sos report -e ceph -k ceph.all=true` from all MON hosts |
| Crash dumps | `ceph crash ls && ceph crash info <id>` |
| Affected daemon logs | `cephadm logs --name osd.<id>` on the server where it runs |

---

## See also

- [Ceph — Diagnostics](../diagnostics/)
- [Ceph — Common Issues](../common-issues/)

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable
