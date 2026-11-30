---
tags:
  - srm
  - troubleshooting
  - vmware
search:
  boost: 1.5
---
# VMware SRM — Common Issues

<div class="kb-summary">
What to check first when a Site Recovery Manager (SRM) recovery, test, reprotect or site connection has a problem.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Test or real recovery?" {shape: rectangle}
s2: "Check VM copies at both sites" {shape: rectangle}
s3: "Find the exact error" {shape: rectangle}
s4: "Get approval before a change" {shape: rectangle}
s5: "Check the result safely" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

!!! danger "Don't retry a recovery until you know what's running"
    Rerunning, canceling or cleaning up could start or stop the **wrong copy** of a VM.

1. Find out whether it's a test or a real recovery. Check **both sites**.
2. Save the exact error, time, plan and step, along with recent tasks and events.
3. Check the [known issues](known-issues.md) and the release notes for your version.
4. For a real recovery, or if you're unsure, follow the [escalation steps](escalation.md)
   **before** you change anything.

Product details come from Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf), unless another guide is linked. The rest is
general safety advice.

---

## Recovery Plan Stuck in "Running"

**Symptoms:** Recovery Plan is running but no progress for >10 minutes; one step shows in-progress indefinitely

**Find out whether this is a test or a real recovery.** Don't cancel it just because it
seems slow. Canceling can leave it half-finished.

1. Check for a **message prompt**. The plan waits until someone answers it. Read the
   instructions and get the right approval before you respond.
2. Check the current step, its timeout, and recent tasks at **both sites**.
3. Check which VM copies are running at **both sites**.
4. Don't rerun a script by hand, because it could repeat a live change.
5. For a real recovery, or if anything is unclear, contact your incident lead and Broadcom
   Support **before** you cancel, rerun, clean up or reprotect anything.

See Broadcom's guides to [recovery plan steps](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/configuring-a-recovery-plan/recovery-plan-steps.html) and [custom step failures](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/configuring-a-recovery-plan/creating-custom-recovery-steps/how-srm-handles-custom-recovery-steps.html).

---

## Protection Group Shows Error

1. Open the group and read the **exact error** for each VM or storage device.
2. Find out whether it uses array-based replication or vSphere Replication.
3. **vSphere Replication:** check its status, the latest replica time, the space at the
   target and the [ports](../../vsphere-replication/architecture/ports.md).
4. **Array-based replication:** ask the storage team to check the array, replication and
   storage adapter (SRA). Use the vendor's guide for that array.
5. Don't remove protection, delete replicas or change replication to clear the error.

---

## Test VMs Won't Power On

1. Keep the test VMs away from production. Check the exact error for each one.
2. Check the recovery site's compute and storage space, then the VM's mappings.
3. If the VM is encrypted, check that its [key is available](../security/encryption.md#encrypted-vms).
4. Check whether a custom step failed. Don't run its command by hand, because **it could
   change production**.
5. **Don't delete its placeholder.** If cleanup is needed, check what's running first, and
   make sure cleanup succeeds before another test.

---

## Failback or Reprotect Fails

1. Check which copies are running at **both sites**, and which has the right data.
2. Make sure the last recovery finished **without errors**. After a disaster recovery, you
   need a **planned migration before reprotect**.
3. Check the site pair, mappings, placeholder datastores and replication at both sites.
4. Check whether a vSphere Replication VM's disk was **resized after recovery**. That makes
   reprotect fail.
5. Follow [how reprotect works](../architecture/how-it-works.md#reprotect-and-failback).
   **Never delete a leftover disk** to make it work.

---

## Site Pair Shows an Error

1. Check it from **both sites**. Note which SRM server or vCenter can't connect.
2. Check DNS, the time, vCenter, and the [SRM ports](../architecture/ports.md) on each side.
3. Check whether a [certificate](../security/encryption.md#certificates) changed or expired.
   Don't accept a new one until you've confirmed it's the right one.
4. Don't skip certificate checks, restart services, replace certificates or break the pair
   to see if it helps. Make sure nothing is running, and use the guide for your version.

---

## Array or Storage Adapter Error

1. Make sure no recovery, test, cleanup or reprotect is running.
2. Check that the array and the SRA are supported for your SRM version.
3. Ask the storage team to check the array, its replication and the SRA account.
4. Don't put passwords or API tokens in commands, and **don't delete the SRA account**.
5. Use the vendor's guide for that array. Keep the SRA logs for support.

---

## See also

- [SRM — Diagnostics](../diagnostics/)
- [SRM — Escalation](../escalation/)
- [SRM — Health Checks](../../operations/health-checks/)

## Verify resolution

- **Alarms cleared:** Home → Alarms — the triggering alarm is no longer active
- **Event log:** confirm no new related error events in the last 5 minutes
- **Safe check:** check the status without changing anything. Don't repeat a recovery, failover, deletion or other live change just to prove the fix worked
- **Monitor:** leave the vSphere Client open for 10 minutes and confirm the issue does not recur
