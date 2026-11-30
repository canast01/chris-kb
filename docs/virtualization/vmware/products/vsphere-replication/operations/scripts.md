---
tags:
  - operations
  - vmware
  - vsphere-replication
description: "Why the old scripts were removed, and how to automate checks safely."
---
# vSphere Replication — Scripts

<div class="kb-summary">
Why the old scripts were removed, and how to automate checks safely.

*Applies to: vSphere Replication 9.0.x*
</div>

```d2
direction: down

start_with_the_required_vm_list: "Start with the required VM list" {shape: rectangle}
use_a_supported_api: "Use a supported API" {shape: rectangle}
treat_errors_as_unknown: "Treat errors as UNKNOWN" {shape: rectangle}
compare_every_vm: "Compare every VM" {shape: rectangle}
alert_someone: "Alert someone" {shape: rectangle}

start_with_the_required_vm_list -> use_a_supported_api
use_a_supported_api -> treat_errors_as_unknown
treat_errors_as_unknown -> compare_every_vm
compare_every_vm -> alert_someone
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

!!! danger "Stop using the old scripts"
    - They only checked VMs in Site Recovery protection groups, so they could **miss
      replicated or unprotected VMs**
    - If no groups were found, one could say **"All 0 VMs are within RPO"**
    - The Python script turned off certificate checks before sending a password, and used
      API addresses that don't match Broadcom's docs
    - Comparing VM names alone can match the wrong VM. Use IDs and the correct vCenter

There isn't a tested replacement script on this page. Use the
[health checks](health-checks.md#run-this-routine) until one is tested with your version.

## Before You Automate a Check

1. Use the API documentation and module for **your exact version**.
2. Use a read-only account, a vault and valid certificates.
3. Start with the approved list of VM IDs and both sites.
4. Check that each VM has the expected replication, latest copy and RPO.
5. Treat errors, missing data, duplicate names or no results as **UNKNOWN, not OK**.
6. Test healthy, broken, missing and unreachable examples before you use it.
7. Send alerts for both problems and UNKNOWN results. **Don't automate Recover.**

Start with Broadcom's [REST API guide](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/using-the-vsphere-replication-rest-api-gateway.html). Check each call before you use it.
Some calls can stop, remove or change replications.

## Verify

- A missing VM, no groups or a failed connection **never** gives an OK result
- The script can only read data, and stores no passwords or tokens
- It reports the site, time, VM ID, RPO and latest replica time

---

## See also

- [vSphere Replication — CLI Reference](../cli-reference/)
- [vSphere Replication — Procedures](../procedures/)
