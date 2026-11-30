---
tags:
  - operations
  - srm
  - vmware
description: "How to test, run and reverse Site Recovery Manager (SRM) recovery plans, and make safe changes to protection."
---
# SRM — Procedures

<div class="kb-summary">
How to test, run and reverse Site Recovery Manager (SRM) recovery plans, and make safe changes to protection.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Test or real recovery?" {shape: rectangle}
s2: "Check VM copies at both sites" {shape: rectangle}
s3: "Refresh and check every custom step" {shape: rectangle}
s4: "Get approval" {shape: rectangle}
s5: "Run the correct task" {shape: rectangle}
s6: "Check the history report and apps" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
s5 -> s6
```

## Before you begin

Product details come from Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf), unless another guide is linked. The rest is
general safety advice. Check the guide for your **exact version**.

!!! danger "Check these before any recovery task"
    - Find out whether it's a **test or a real recovery**.
    - Check which VM copies are running at **both sites**.
    - **Never run a plan you haven't tested.** A run stops replication and changes both
      sites. Reversing that can take a long time and cause a long outage.
    - Get the right approval, and agree who can stop the work.

---

## Planned Migration

!!! danger "This is a real move, not a test"
    It tries to shut down the protected VMs and start them at the recovery site. It does a
    final sync to prevent data loss, but **don't promise zero data loss**.

1. Make sure both sites are running, and the plan passed a recent
   [safe test](#safe-recovery-test).
2. Check replication, capacity, backups, encryption keys, networks and full inventory
   mappings. If you'll use vMotion, check its requirements too.
3. Select the global refresh icon, then check **every custom step**. Custom steps can be
   missing from the list and **still run**.
4. Make sure the app owners are ready, and someone can answer prompts. Get final approval.
5. Select the correct plan, then **Run**. Read the warning before you confirm it, then
   select **Planned Migration**. Check the plan and sites again before you finish.
6. Watch **Recovery Steps**. If there's an error, **stop and don't rerun it yet**. Check
   the VM copies at both sites and follow the
   [failed step advice](#resolve-a-failed-recovery-plan-step).
7. Check that the VMs, apps and data are correct. Keep people off the old copies.

**The VMs aren't protected until reprotect succeeds.** To move back, you'll need to
[reprotect](#reprotect), then do another planned migration.

---

## Emergency Failover (Disaster Recovery)

Follow [Run a Disaster Recovery](#run-a-disaster-recovery-protected-site-down).

---

## Reprotect

!!! danger "Reprotect can't be undone"
    It reverses replication, so data at the original site can be **overwritten**. Before
    you start, confirm which copies have the right data and get approval.

1. Make sure the original site is available, including vCenter, ESXi, SRM and their
   databases.
2. Make sure the last recovery finished with **no errors**. After a disaster recovery, do
   a **planned migration first**. If it has errors, check both sites and get approval
   before each rerun.
3. Check the mappings and placeholder datastores at **both sites**. If a vSphere
   Replication VM's disk was resized after recovery, **stop**, because reprotect will fail.
4. **If you use vSphere Replication, check whether its type could change.** In 9.0,
   reprotect automatically switches to enhanced replication if both sites support it. In
   9.0.1, it doesn't change the type. Check the rules for your version, and the
   [ports](../../vsphere-replication/architecture/ports.md#enhanced-replication) in **both
   directions**.
5. Select the correct plan, then **Reprotect**. Confirm that you understand it can't be
   undone. Check the plan again before you finish.
6. **Don't use Force Cleanup** just to clear an error. It **ignores cleanup errors**, so
   ask Broadcom Support first.
7. When it's done, open the plan's **History** and export the report. **Check every
   error.** The plan can show **Ready** even if reprotect had errors, and some VMs might
   then fail to recover.
8. Fix the errors, check that replication is healthy, then run an approved
   [safe test](#safe-recovery-test).
9. Review every custom step, because it may be wrong for the **new recovery site**.

If the original site can't be restored, reprotect isn't available. Contact Broadcom Support
before you reinstall or re-pair anything.

---

## Failback

Failback is a planned migration in the other direction. Reprotect reverses the existing
protection groups and plans, so **you don't rebuild them by hand**.

1. Make sure [reprotect](#reprotect) succeeded. Check its **history report**, not just
   whether the plan says **Ready**.
2. Check replication, mappings, capacity, networks, keys and custom steps for the new
   direction.
3. Run an approved [safe test](#safe-recovery-test), then get approval to move back.
4. Follow the [planned migration](#planned-migration) steps.
5. Check the apps and data, then [reprotect](#reprotect) again.

---

## SRM Alarms and Monitoring

1. Record the exact alarm, when it happened and which site it's from. Check tasks at
   **both sites**.
2. Find out whether a recovery, test, cleanup or reprotect is running.
3. Use the [health checks](health-checks.md) and
   [common issues](../troubleshooting/common-issues.md).
4. **Don't restart SRM just to clear an alarm.** That could interrupt a recovery. Ask the
   incident lead and Broadcom Support first.

---

## Quarterly DR Drill Process

Agree how often to run drills with the app owners, using your company's rules.

1. Choose the plan, what success looks like, the app owners and who can stop the drill.
2. Review **every custom step**, the test network, and whether any VMs will be suspended.
3. Get approval, then follow **every** [safe test step](#safe-recovery-test).
4. Have the app owners check their apps and data. Record the timing, but remember that **a
   real recovery can take longer**.
5. Make sure cleanup succeeds, then check any systems that the custom steps use.
6. Give every problem an owner and a due date. Fix the problems, then get approval to test
   again.

---

## Update Network and Resource Mappings

1. Make sure nothing is running at either site. Save the current mappings and get approval.
2. Check the correct network, folder and resource for **every affected VM**. Don't rely on
   matching names.
3. Use the guide for your version. Reprotect needs mappings in **both directions**.
4. Check [NSX and firewall rules](../architecture/integrations.md#networks-and-nsx) at both
   sites.
5. Check the affected VMs, groups and plans for errors, then make a new
   [configuration export](backup-restore.md#export-the-configuration).
6. Before you rely on the change, run an approved [safe test](#safe-recovery-test).

---

## Upgrade SRM Appliance

Follow the [upgrade steps](install-upgrade.md). **Back up the SRM database first**, check
that the versions work together, and use the right order. A snapshot isn't enough.

---

## Create a Protection Group

1. Check which VMs need protection, and how much data each app can afford to lose (RPO).
2. Set up replication and wait for the first copy to finish. The lowest RPO depends on
   your product and version.
3. Check the mappings and placeholder datastores at **both sites**.
4. Create the group using the guide for your version. For arrays, also use the vendor's
   guide.
5. Compare **every VM** with your approved list, and fix every error. An empty list
   **doesn't mean healthy**.
6. Add the group to the right recovery plan. A group on its own **doesn't recover VMs**.

---

## Create a Recovery Plan

1. Check the sites, protection groups, mappings and app owners.
2. Create the plan using the guide for your version. Don't use special characters in its
   name, because they can make IP changes fail.
3. Start services that others depend on first, such as DNS, sign-in and databases.
4. Choose a test network that can't reach production. If you use an automatic network,
   it's isolated **only if there are no site-level mappings**.
5. Follow the [custom step rules](#add-custom-steps-to-a-recovery-plan), and check each
   VM's steps too.
6. Set who can [test and run the plan](../security/access-control.md#assign-roles).
7. Fix every error, then run an approved [safe test](#safe-recovery-test). **Don't run a
   plan that hasn't been tested.**

---

## Safe Recovery Test

!!! danger "A test can still change production"
    **Custom steps can change live systems during a test**, even when the test VMs are
    isolated. Cleanup may not undo those changes.

1. **Select the global refresh icon first.** Custom steps can be missing from the list
   and **still run**. Then check **every custom step**: the plan's **Test Steps** and **Recovery Steps**, and each
   VM's **Pre-Power On Steps** and **Post-Power On Steps**. Find out what each command
   changes, where it runs and which account it uses. **If a step could change production,
   or you're not sure, don't start the test.**
2. Check the replication, capacity, backups and **test network**. If you assign a test
   network, make sure it can't reach production. An automatic network is isolated **only
   if there are no site-level mappings**.
3. Check whether the plan **suspends VMs at the recovery site**. If it does, they're
   really suspended during the test. Get approval for that too.
4. Give the tester only the **Test** permission, and make sure someone can answer prompts.
5. Select the correct plan, then **Test**. Check the screen says it's a test before you
   continue. **Don't use Run.**
6. Check every step and warning. Test the apps, and keep them away from production.
7. Run **Cleanup** and make sure it succeeds **before** another test or real recovery.
8. Check any systems the custom steps use, and record the results.

Broadcom's guides explain [testing plans](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/testing-a-recovery-plan.html) and [custom steps](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/configuring-a-recovery-plan/creating-custom-recovery-steps.html).

---

## Run a Disaster Recovery (Protected Site Down)

!!! danger "This is a real recovery, and both VM copies could end up running"
    SRM **tries** to sync storage and shut down the protected VMs. If it can't shut them
    down, it **still starts their copies** at the recovery site.

1. Check whether the protected site and its VMs are really down. **Losing contact with a
   site doesn't prove its VMs are off.**
2. Get your incident lead's approval. Agree who will keep users and apps away from the old
   copies, and how much data loss is acceptable.
3. Check the plan, its custom steps, the replicas and the recovery site. Make sure someone
   can answer prompts.
4. Select the correct plan, then **Run** and **Disaster Recovery**. Check the plan, sites
   and recovery type before you continue. Don't use **forced recovery** unless Broadcom's
   steps for your version and your storage team say it's needed.
5. Check **every warning**. If a plan-level command fails, later steps **keep running**. If
   a command that runs before a VM is powered on fails, **that VM isn't powered on**.
6. Check the apps and the age of their data, and record both.

**If the protected site comes back:** keep people and apps off its old copies, and **don't
start reprotect**. Check which VM copies are running and which data is newest. Broadcom says
running the plan again can turn off the protected VMs. **Get your incident lead's approval
first**, and contact Broadcom Support if anything is unclear. See Broadcom's guides to
[running a plan](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/performing-a-planned-migration-or-disaster-recovery-by-running-a-recovery-plan.html) and [reprotect requirements](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/reprotecting-virtual-machines-after-a-recovery/preconditions-for-performing-reprotection.html).

---

## Add a VM to an Existing Protection Group

1. Get approval from the VM's owner. Check its network, encryption keys, data loss target
   (RPO), and everything it depends on.
2. Set up replication. For vSphere Replication, use its
   [replication steps](../../vsphere-replication/operations/procedures.md#configure-replication-for-a-vm). For arrays, use the vendor's
   guide.
3. Wait for the first copy to finish, then check its time.
4. Add the VM to the right group using the guide for your version.
5. Check its mappings, placeholder, startup order and custom steps. If it's already in
   other plans, **its steps can run in those plans too**.
6. Make sure the VM and group have no errors, then run an approved
   [safe test](#safe-recovery-test).

---

## Change RPO on a vSphere Replication VM

1. Ask the app owner how much data they can afford to lose. Check the RPO limits for your
   **exact version and replication type**.
2. Check the network, storage, and any RPO alarms. A lower RPO can create more work.
3. Record the current setting, get approval, and change it using the
   [vSphere Replication](../../vsphere-replication/operations/procedures.md) guide for your version.
4. Check the time of the latest copy over several RPO periods. **A saved setting doesn't
   prove the target is being met.**

---

## Remove VM from Protection (Decommission)

!!! danger "Removing replication can delete the replica"
    It can also delete **seed disks you supplied**. Before you start, make sure a backup
    can be restored, and get the VM owner's approval.

1. Check that the VM is the right one, and that **no recovery or failback needs its
   replica**. Check which copies are running at both sites.
2. Record its protection group, plans, replica location, seed disks and custom steps.
3. Find out what else uses that storage. With array-based replication, **other VMs may
   share the same datastore**. Ask the storage team first.
4. Remove protection using the guide for your version, then check the other VMs.
5. Only stop replication if the owner has approved it as well. For vSphere Replication,
   follow the [stop replication steps](../../vsphere-replication/operations/procedures.md#stop-replication). **If Retain replica disks
   isn't selected, all replica files and seed disks are deleted.**
6. **Don't delete files by hand** because they look unused. Update the recovery records and
   make a new configuration export.

---

## Add Custom Steps to a Recovery Plan

!!! danger "Custom steps can run during a test"
    **Don't test a new step with a recovery plan until you know it can't change
    production.** Cleanup may not undo its changes.

Broadcom's 9.1 guides differ: one says tests and real recoveries **share** custom steps,
and another has separate **Test Steps** and **Recovery Steps** for plan-level steps. A VM's
steps appear in **every plan that includes it**. Check both types and every VM.

- **Where it runs:** on the SRM server, where it uses the service account, or in the
  recovered VM
- **Test or recovery:** scripts can check `VMware_RecoveryMode`. Confirm the exact values
  for your version. If the script isn't certain it's a real recovery, it **must not change
  live systems**
- **Testing:** test the script away from production first
- **Prompts:** these pause the plan until someone answers
- **After reprotect:** steps run at the **new recovery site**. Check any site names,
  addresses or network settings in them

See Broadcom's guide to [custom steps](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/configuring-a-recovery-plan/creating-custom-recovery-steps.html).

---

## Resolve a Failed Recovery Plan Step

**Find out whether this is a test or a real recovery.** SRM doesn't always stop when a step
fails:

| What failed | What happens |
|---|---|
| Plan-level command | SRM shows a warning, and later custom steps **keep running** |
| Command before a VM is powered on | The remaining commands in that batch don't run, and **that VM isn't powered on** |
| Message prompt | Prompts don't fail. The plan waits for an answer |

1. Record the failed step, its error, and what has already finished at **both sites**.
2. Check which VM copies are running at **both sites**.
3. **Don't run the script again by hand.** It could repeat a live change. Test any fix away
   from production.
4. For a real recovery, or if anything is unclear, contact your incident lead and Broadcom
   Support **before** you cancel, rerun, clean up or reprotect anything.

See Broadcom's guide to [custom step failures](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/configuring-a-recovery-plan/creating-custom-recovery-steps/how-srm-handles-custom-recovery-steps.html).

---

## Configure SRM Email Notifications

The 9.0 guide says SRM email alerts use the **standard vCenter alarms**. Set them up using
the vCenter guide for your version. Send a safe test alert, and make sure the right people
get it. **Don't start a recovery to test an email.** Keep another way to contact people in
case email is down.

!!! danger "Don't use Message steps for updates"
    A Message step **pauses the plan until someone responds**. If nobody knows it's
    waiting, the **recovery can get stuck**. Only use one when someone needs to make a
    decision and will be there to respond.

---

## See also

- [SRM — Health Checks](../health-checks/)
- [VMware SRM — Common Issues](../../troubleshooting/common-issues/)
- [SRM — CLI Reference](../cli-reference/)

## Verify

- You used the steps for your **exact version**
- VMs, apps and data are correct at **both sites**, and people can't use the old copies
- The plan's **history report** has been checked, not just its **Ready** status
- Every expected VM is protected, and its latest copy is recent enough
- Custom steps didn't change anything unexpected
