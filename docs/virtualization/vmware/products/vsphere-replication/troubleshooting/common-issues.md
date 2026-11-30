---
tags:
  - troubleshooting
  - vmware
  - vsphere-replication
search:
  boost: 1.5
description: "How to check replication errors, RPO, network, storage and appliance problems safely."
---
# vSphere Replication — Common Issues

<div class="kb-summary">
How to check replication errors, RPO, network, storage and appliance problems safely.

*Applies to: vSphere Replication 9.0.x*
</div>
![vSphere Replication — Common Issues](../../../../../assets/virtualization-vmware-vsphere-replication-troubleshooting-co.svg)

```d2
direction: down

check_which_vm_and_site: "Check which VM and site" {shape: rectangle}
save_the_exact_error: "Save the exact error" {shape: rectangle}
check_replication_status: "Check replication status" {shape: rectangle}
find_the_cause: "Find the cause" {shape: rectangle}
check_the_result: "Check the result" {shape: rectangle}

check_which_vm_and_site -> save_the_exact_error
save_the_exact_error -> check_replication_status
check_replication_status -> find_the_cause
find_the_cause -> check_the_result
```

## Diagnostic Flow

Record the VM ID, both sites, time, exact error and **latest usable replica**. Don't remove
a replication, run Recover or delete files just to clear an error.

## Before you begin

- **Version:** these steps were checked against the **9.0** guide. In 9.1, the separate
  vSphere Replication appliance is **deprecated**, so check
  [Release Notes](../release-notes.md) before you install or upgrade
- **Site Recovery:** safe recovery tests use a **recovery plan**, not vSphere
  Replication's **Recover** button
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check **both sites** before you change anything
- **Testing:** these steps follow Broadcom's docs, but **weren't run on real systems**

## Connection Error

Check the replication mode first. Legacy and Enhanced use different hosts and ports. Test the
exact path from the **source system** to the correct target with the
[port guide](../architecture/ports.md). Check the return path, DNS, time, certificates and
firewall logs too. Don't turn off certificate checks.

## RPO Violation

Check when the last replica finished and how much data changed. Also check the network,
storage, first copy, quiescing and target capacity. During a first copy, RPO alerts can
continue while later changes catch up. Don't pause and resume replication repeatedly. If
you change its RPO, get the data owner's approval.

## VM Not Active, Paused or in Error

- **Not Active:** check whether the source VM is powered off before you change anything
- **Paused:** find out who paused it and why, then plan when to resume
- **New disk:** decide whether it should be replicated, then follow the reconfigure steps
- **Wrong seed disk:** don't overwrite it. The source and seed UUIDs must match

Use **Site Pair → Issues**, and follow
[Broadcom's problem guide](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/monitoring-and-managing-replication-in-vsphere-replication/identifying-replication-problems-in-the-issues-tab.html).

## Target Datastore Full

Add space using your storage team's approved steps. Check all replicas, recovery points and
other VMs that use it. **Don't delete replica, snapshot or VMDK files by hand.** After adding
space, check the replication and its latest replica.

## Appliance or Site Pair Problem

Save the version, status, errors and support bundle **before** you restart anything. Don't
delete logs, expand a system disk with Linux commands, unregister extensions or recreate
the pair as a quick fix. Use the appliance steps for your version. If several replications
or both sites are affected, contact Broadcom Support.

## Failed Recovery

Stop further recovery actions. Work out which VM is running and which data is newest. Don't
start the source VM or connect the target network until you know. Save the replication state
and errors, then contact the incident lead and Broadcom Support. A failed wizard **doesn't
prove that nothing changed**.

## Verify resolution

- The exact VM and replication are healthy, with a recent usable replica
- All required paths, target storage and the site pair work
- Backups still work, and nobody started both copies
- A safe recovery plan test and cleanup work, if needed

---

## See also

- [vSphere Replication — Diagnostics](../diagnostics/)
- [vSphere Replication — Escalation](../escalation/)
- [vSphere Replication — Health Checks](../../operations/health-checks/)
