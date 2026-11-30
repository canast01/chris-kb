---
tags:
  - operations
  - vmware
  - vsphere-replication
description: "How to replicate, test, recover and fail back VMs without mistaking a real recovery for a test."
---
# vSphere Replication — Procedures

<div class="kb-summary">
How to replicate, test, recover and fail back VMs without mistaking a real recovery for a test.

*Applies to: vSphere Replication 9.0.x*
</div>

```d2
direction: down

check_both_sites: "Check both sites" {shape: rectangle}
choose_the_right_vm: "Choose the right VM" {shape: rectangle}
test_with_a_recovery_plan: "Test with a recovery plan" {shape: rectangle}
recover_only_if_approved: "Recover only if approved" {shape: rectangle}
check_the_app_and_data: "Check the app and data" {shape: rectangle}

check_both_sites -> choose_the_right_vm
choose_the_right_vm -> test_with_a_recovery_plan
test_with_a_recovery_plan -> recover_only_if_approved
recover_only_if_approved -> check_the_app_and_data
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

!!! danger "Recover isn't a test"
    vSphere Replication's **Recover** wizard offers two kinds of **real recovery**, and
    neither is a test. Don't use it for a drill. Use the
    [safe recovery test](#safe-recovery-test) instead.

## Configure Replication for a VM

Check licensing, compatibility, network access, free space and the target datastore. Make
sure another tool isn't using the VM in a way that isn't supported. Then use
**Site Recovery → Open Site Recovery → the site pair → Replications → New**.

| Setting | What to check |
|---|---|
| Mode | Version 9.0.3 and later **only support Enhanced** replication |
| RPO | How much data you could lose, and what your network can handle. Under 5 minutes needs another subscription. With OS quiescing, it must be **at least 15 minutes** |
| Saved recovery points | Up to 24. vSphere Replication **doesn't warn you** if your RPO is too long to create the number you want. 9.1.x is the **last release with this feature** for vSphere Replication |
| Quiescing | Check app and backup support. Quiescing with vSphere Replication and backing up the same VM **isn't supported** |
| Encryption | Required for Enhanced replication. Always on for encrypted VMs |

Start with one test VM. After the first full copy, wait for the replication to become healthy,
and check that it meets its RPO. See [configuring a replication](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/configure-a-replication.html).

## Configure Several VMs

Use small groups, so you don't fill the network or datastore. Check **each** VM's target
datastore, disks and RPO. A selected VM isn't protected until its first copy finishes.

## Change RPO for an Existing Replication

Record the current settings, and check the network and target storage. Don't change the
VM's hardware **while you reconfigure replication**. Afterwards, check that it meets the
new RPO. See [reconfiguring](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/reconfiguring-replications.html).

## Pause and Resume Replication

While replication is paused, **the copy gets older**. Agree on when to resume, and make
sure the team knows the recovery point will be older. After you resume, check that the
replication is healthy and meets its RPO again.

## Fix a Replication Problem

Use **Site Pair → Issues** to find the cause. Save the exact error, events and logs.

| Problem | What to check |
|---|---|
| **Not Active** | Whether the VM is powered off |
| **Error** after adding a disk | Whether the new disk should be replicated |
| **Error** with a seed disk | Whether the source and seed disk **UUIDs match** |
| **RPO Violation** | Network, change rate, storage and whether the RPO is realistic |

Don't remove and recreate a replication as a quick fix. **It can delete your only copy at
the target.** See [replication problems](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/monitoring-and-managing-replication-in-vsphere-replication/identifying-replication-problems-in-the-issues-tab.html).

## Change the Target Datastore

Check free space, host access and the effect on replication. Follow the steps for your
version, and watch the replication until it's healthy again. Don't move replica files by
hand. See [reconfiguring](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/reconfiguring-replications.html).

## Stop Replication

!!! danger "This can delete replica and seed disks"
    If **Retain replica disks** isn't selected, **all replica files and seed disks are
    deleted**. This includes seed disks you supplied. Check your backups, and get
    approval first.

Save the VM name, target datastore and replica location. The sites need to be connected to
stop replication on **both** sides. **Force stop** has extra steps and can leave replication
running on the other side. Retaining disks isn't a backup. See
[stopping replication](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/stop-replication-of-a-virtual-machine.html).

## Safe Recovery Test

Use **Test** on a **Site Recovery recovery plan**. This needs Site Recovery (formerly SRM),
not only vSphere Replication:

1. Check the replication, recovery plan, capacity, backups and **test network**. If you
   assign a test network, make sure it can't reach production. An automatic network is
   isolated **only if there are no site-level mappings**.
2. Find out whether the plan **suspends VMs at the recovery site**. If it does, they're
   really suspended during the test. Get approval for that too.
3. Give the tester only the **Test** permission. It's separate from the permission to run
   a real recovery.
4. In Site Recovery, **select the global refresh icon first**. Custom steps can be missing
   from the list and **still run**. Then check **every custom step** in the plan and on each VM. These steps **can change
   production during a test**, and Cleanup may not undo it. If a step could do that, or
   you're not sure, **don't start the test**. See Broadcom's [custom steps guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/configuring-a-recovery-plan/creating-custom-recovery-steps.html).
5. Select the correct plan, then **Test**. Check the screen says it's a test before you
   continue. **Don't use Run or vSphere Replication's Recover wizard.**
6. Test the apps and data, and keep them away from production systems.
7. Run **Cleanup** and make sure it succeeds **before** another test or real failover.

Broadcom says replication continues during a test. See [Broadcom's guide to testing recovery plans](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/testing-a-recovery-plan.html) and
[test compared with a real recovery](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/differences-between-testing-and-running-a-recovery-plan.html). If you don't have Site Recovery, use an approved test restore from a
**separate backup** in an isolated environment. That tests your backup, not this replica.

## Recover a VM

!!! danger "This is a real recovery"
    Get approval from the incident lead and app owner. Make sure that the source and
    recovered VMs **can't both be used at once**. If you're not sure which copy has the
    right data, stop and get help.

At the target site, open **Replications → Incoming**, select the correct VM, then **Recover**.
You can recover **one VM at a time**:

| Choice | Result |
|---|---|
| **Synchronize recent changes** | Copies the latest data first. The source data must be available, and the source VM must be **powered off** |
| **Use latest available data** | Doesn't copy newer changes. You **lose any data changed since the last replication** |

Check the folder, compute resource, disks and whether to power on the VM. Its network
adapters are **disconnected** to protect production. Check the VM before you connect the
right network. Saved recovery points become snapshots without memory. Choose one only after
you've checked its data, because reverting discards newer changes. See
[recovering a VM](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/performing-a-recovery-with-vsphere-replication/recover-virtual-machines-using-vsphere-replication.html).

After a successful recovery, don't start the old source VM. If recovery fails, save the
error before you try anything else.

## Failback

Failback is **manual and can replace newer data**. Back up the current VM, agree which site
has the right data, and plan downtime. For vSphere Replication without Site Recovery:

1. Keep the original source VM **off**. Save its VM and disk details.
2. Before you configure reverse replication, **unregister** the original VM from the
   source site's inventory. **Don't choose Delete from Disk.** Its disks are used as seeds.
3. Follow [Broadcom's failback steps](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/performing-a-recovery-with-vsphere-replication/failback-of-virtual-machines-in-vsphere-replication.html)
   to set up replication **from the target back to the source**.
4. Wait for it to become healthy. Then plan and approve a **separate real recovery** to
   the source site.
5. Check the app and data. Make sure only one copy is in use, then protect it again.

If you recovered with a Site Recovery plan, use its **reprotect** and planned migration
steps instead. Don't mix the two methods.

## Use Seed Disks

To copy disk files to use as seeds, **power off the source VM first**. Source and seed disk
UUIDs must match. To send only the changed blocks, both sites need **vSphere Replication 9.0
and ESXi 8.0**. Otherwise, every block can be copied.

Use VMware disk tools, not Linux copy commands. Make sure nothing else uses the seed, and
check the warnings before you choose it. See
[replication seeds](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/replicating-virtual-machines-using-replication-seeds.html).

## Upgrade

Use [Install & Upgrade](install-upgrade.md#upgrade-process). Don't deploy a new appliance
with the old appliance's IP address.

## Verify

- You used the right site, VM and replication, and know which copy is in use
- Replication is healthy and meets its RPO, or the risk has been approved
- A test used a recovery plan, and **Cleanup succeeded**
- After a real recovery, the app works and the other copy can't be started by mistake

---

## See also

- [vSphere Replication — Health Checks](../health-checks/)
- [vSphere Replication — Common Issues](../../troubleshooting/common-issues/)
- [vSphere Replication — CLI Reference](../cli-reference/)
