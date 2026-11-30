---
tags:
  - troubleshooting
  - srm
  - vmware
  - known-issues
description: "Known SRM problems from the Broadcom 9.0 guide, with what to check before you change anything."
---
# VMware Site Recovery Manager — Known Issues and Error Codes

<div class="kb-summary">
Known Site Recovery Manager (SRM) problems from Broadcom's 9.0 guide, and what to check before you change anything.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Test or real recovery?" {shape: rectangle}
s2: "Check VM copies at both sites" {shape: rectangle}
s3: "Save the exact error" {shape: rectangle}
s4: "Get approval" {shape: rectangle}
s5: "Follow the fix for your version" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

!!! danger "Never delete a disk to clear an error"
    It could be the **only good copy** of a VM. Find out which VM and replication use it,
    and which copy has the right data. Contact Broadcom Support before you remove it.

1. Find out whether this is a **test or a real recovery**, and which VM copies are running
   at **both sites**.
2. Save the exact error, time, plan and step. Don't rerun, cancel or clean up anything yet.
3. For a real recovery, contact your incident lead and Broadcom Support first. "Run it
   again" in the guide **doesn't mean it's safe in your situation**. Get approval first.

## Recovery and Reprotect

These come from Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf). "Not listed" means its troubleshooting entry doesn't name
the version.

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| Reprotect shows `Operation timed out: 1080 seconds` | Not listed | Finding the storage devices takes too long, so the sync can't finish in time | Wait for both to finish. The guide then says to run a test. Use the [safe test steps](../operations/procedures.md#safe-recovery-test) | Not listed |
| Reprotect says placeholders need repair | Not listed | A host may not be able to see the placeholder datastore | Fix the placeholder datastore, get approval, then run reprotect again | Not listed |
| An encrypted VM won't power on | Not listed | Its key isn't available at the recovery site | Check the [encryption requirements](../security/encryption.md#encrypted-vms), then follow the guide's full steps. They remove the VM from the inventory and register it again, so get approval | Not listed |
| Cleanup fails just after hosts leave maintenance mode following a restart | Not listed | Cleanup was tried within 10 minutes of restarting the recovery site hosts | Wait at least 10 minutes. Check the hosts and test VMs before you try again | Not listed |
| Canceling a plan seems stuck | Not listed | Canceling waits for the sync to finish or time out. The default limit is 60 minutes | Waiting is one of the guide's options. The other pauses replication, so get approval and Support's advice first | Not listed |
| IP changes fail during a test | Not listed | The recovery plan's name has special characters | Remove them from the plan name | Not listed |
| A placeholder is left after its protection group **and** recovery plan are both deleted | Not listed | It can become orphaned and stop you creating a new group | Make sure **both** are gone and it really is a placeholder. Only then follow the guide's cleanup steps | Not listed |

## Display Problems

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| **Custom steps disappear from the list** | Not listed | This can happen after you edit a step in test view. **The steps still run** | Select the global refresh icon, then check every step **before** any test or recovery | Not listed |
| Steps still show `Running` after the plan has finished | Not listed | The page shows an old status | Select the global refresh icon. Check the plan, tasks and VMs, because a step may really be running | Not listed |

Check the release notes for your **exact version** too. This isn't a full list.

---

## See also

- [VMware SRM — Common Issues](../common-issues/)
- [VMware vSphere Replication — Known Issues](../../vsphere-replication/troubleshooting/known-issues.md)
- [VMware vCenter — Known Issues](../../vcenter/troubleshooting/known-issues.md)
