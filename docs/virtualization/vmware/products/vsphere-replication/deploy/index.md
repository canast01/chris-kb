---
tags:
  - deployment
  - vmware
  - vsphere-replication
search:
  boost: 1.5
description: "How to plan, install and test vSphere Replication without starting a real migration."
---
# vSphere Replication — Deploy

<div class="kb-summary">
How to plan, install and test vSphere Replication without starting a real migration.

*Applies to: vSphere Replication 9.0.x*
</div>

```d2
direction: down

check_versions_and_licenses: "Check versions and licenses" {shape: rectangle}
check_both_sites: "Check both sites" {shape: rectangle}
install_using_the_right_guide: "Install using the right guide" {shape: rectangle}
replicate_one_test_vm: "Replicate one test VM" {shape: rectangle}
test_with_a_recovery_plan: "Test with a recovery plan" {shape: rectangle}

check_versions_and_licenses -> check_both_sites
check_both_sites -> install_using_the_right_guide
install_using_the_right_guide -> replicate_one_test_vm
replicate_one_test_vm -> test_with_a_recovery_plan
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
    [safe recovery test](../operations/procedures.md#safe-recovery-test) instead.

!!! danger "Planned migration isn't a test"
    The old "non-destructive" test used a planned migration. That can **turn off the source
    VM and start its copy**. If you followed it, check which VM is active and which data
    is newer **before you turn anything on or reverse replication**.

## Phase 1 — Plan

- Choose a supported product and version for **both sites**. For a new setup, check the
  [9.1 install guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/protection-and-recovery-installation.html) first
- Confirm licensing, compatibility, network ports and bandwidth
- Check DNS, time, certificates, target storage and backups at both sites
- Choose each VM's RPO, saved recovery points and app recovery plan
- Use separate roles for replication, recovery plan tests and real recovery

vSphere Replication is included with **some** vSphere editions. If you move a VM to an
unlicensed host, its replication **stops**. See
[licensing](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/vsphere-replication-system-requirements/vsphere-replication-licensing.html).

## Phase 2 — Install Both Sites

Follow the installation guide for your version. Install **one** appliance for each vCenter,
and add servers only if you've checked the current limits. Use valid certificates and
limited accounts. Keep passwords out of commands and templates. Don't create a second
appliance to fix the first one.

## Phase 3 — Pair the Sites

Check the site names, vCenter names, certificate fingerprints, time and network paths on
**both sides** before you pair them. Record the result. Don't delete and recreate an
existing pair as a quick certificate fix.

## Phase 4 — Protect One Test VM

Choose a VM you can lose, with **no production data**. Follow
[the replication steps](../operations/procedures.md#configure-replication-for-a-vm), then
wait for its first copy. Check its disks, target datastore, replica time and RPO. Don't
start with a whole folder or cluster.

## Phase 5 — Check Monitoring

Use [Health Checks](../operations/health-checks.md#run-this-routine). Set alerts for missing
VMs, RPO violations, replication errors, low storage, expiring certificates and failed
checks. Make sure they go to the right team.

## Phase 6 — Test Recovery

Use **Test** on a Site Recovery plan in a separate test network, then run **Cleanup**. Follow
the [safe test steps](../operations/procedures.md#safe-recovery-test). If you don't have Site Recovery, test restoring a separate
backup. **Don't use Recover or planned migration as a test.**

## Verify

- Both sites use supported versions, are connected and can use the required ports
- The right VM has a healthy, recent replica, with all its disks
- Alerts work, and a missing VM or failed check isn't reported as healthy
- The recovery plan test worked, and Cleanup succeeded
- Separate backups have been restored and tested

---

## See also

- [vSphere Replication — How It Works](../architecture/how-it-works/)
- [vSphere Replication — Health Checks](../operations/health-checks/)
- [vSphere Replication — Common Issues](../troubleshooting/common-issues/)
