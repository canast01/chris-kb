---
tags:
  - troubleshooting
  - vsphere-replication
  - vmware
  - known-issues
description: "Replication symptoms to check, without unsafe fixes or unsupported commands."
---
# VMware vSphere Replication — Known Issues and Error Codes

<div class="kb-summary">
Replication symptoms to check, without unsafe fixes or unsupported commands.

*Applies to: vSphere Replication 9.0.x*
</div>
![VMware vSphere Replication — Known Issues and Error Codes](../../../../../assets/virtualization-vmware-vsphere-replication-troubleshooting-kn.svg)

```d2
direction: down

record_the_error: "Record the error" {shape: rectangle}
check_version_and_mode: "Check version and mode" {shape: rectangle}
check_known_issues: "Check known issues" {shape: rectangle}
find_the_cause: "Find the cause" {shape: rectangle}
escalate_if_unsure: "Escalate if unsure" {shape: rectangle}

record_the_error -> check_version_and_mode
check_version_and_mode -> check_known_issues
check_known_issues -> find_the_cause
find_the_cause -> escalate_if_unsure
```

## Before you begin

- **Version:** these steps were checked against the **9.0** guide. In 9.1, the separate
  vSphere Replication appliance is **deprecated**, so check
  [Release Notes](../release-notes.md) before you install or upgrade
- **Site Recovery:** safe recovery tests use a **recovery plan**, not vSphere
  Replication's **Recover** button
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check **both sites** before you change anything
- **Testing:** these steps follow Broadcom's docs, but **weren't run on real systems**

These are symptoms, **not confirmed product bugs**. Check your exact version's release notes
and known issues. For 9.1.2, start with
[Broadcom's release notes](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/release-notes/protection-and-recovery-9120-release-notes.html).

## Replication

| Symptom | What to check |
|---|---|
| Target datastore full | Free space, replicas, other VMs and alerts. **Don't delete files by hand** |
| Seed disk error | The source and seed UUIDs, storage access and version requirements. The source VM must be off while its disk files are copied |
| Quiescing problem | Guest OS support, VMware Tools, app logs, backup jobs and a supported RPO |
| RPO alert | Latest replica time, changed data, bandwidth and storage |
| Replication stuck | Site pair, mode, network, storage, VM changes and the exact error. **Don't reset CBT** |

## Appliance and Site Pair

| Symptom | What to check |
|---|---|
| Management page unavailable | Name, DNS, time, certificate, port and appliance health. Don't restart an unknown service |
| Site not connected after a certificate or vCenter change | Supported steps for both products, certificate fingerprints and compatibility |
| Replication fails after moving to 9.0.3 or later | Whether **both sites** are ready for Enhanced replication |
| Errors after an appliance IP changes during convergence | The release notes and exact upgrade steps. Don't remove replications as a fix |

Broadcom lists issues by version. A symptom here doesn't mean you have the same issue.

---

## See also

- [vSphere Replication — Common Issues](../common-issues/)
- [VMware SRM — Known Issues](../../srm/troubleshooting/known-issues.md)
- [VMware vCenter — Known Issues](../../vcenter/troubleshooting/known-issues.md)
