---
tags:
  - architecture
  - vmware
  - vsphere-replication
description: "How vSphere Replication works with vCenter, Site Recovery, storage and networks."
---
# vSphere Replication — Integrations

<div class="kb-summary">
How vSphere Replication works with vCenter, Site Recovery, storage and networks.

*Applies to: vSphere Replication 9.0.x*
</div>

```d2
direction: down

check_both_sites: "Check both sites" {shape: rectangle}
check_product_compatibility: "Check product compatibility" {shape: rectangle}
protect_each_account: "Protect each account" {shape: rectangle}
test_replication: "Test replication" {shape: rectangle}
test_a_recovery_plan: "Test a recovery plan" {shape: rectangle}

check_both_sites -> check_product_compatibility
check_product_compatibility -> protect_each_account
protect_each_account -> test_replication
test_replication -> test_a_recovery_plan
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

## vCenter

Use a supported version at **both sites**. The vSphere Client includes a Site Recovery
plug-in. Don't remove extensions or use an admin password in a command to check it. Use the
user interface, and contact Broadcom Support before you clean up a failed appliance.

## Site Recovery

Site Recovery uses **protection groups** and **recovery plans** to organize recovery.
Replication can be healthy while a recovery plan still has errors, so check both. Testing
and running a plan need **different permissions**. Use [Safe Recovery Test](../operations/procedures.md#safe-recovery-test) for
drills.

Only one plan can test or recover a protection group at a time. Before reprotecting, follow
Broadcom's requirements. After a disaster recovery, you may need a **planned migration**
first. Don't reverse replication by hand if the recovery plan is managing it. See
[Broadcom's plan guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans.html).

## Networks and Ports

Legacy and Enhanced replication use different data paths. Use [Ports](ports.md) for your mode
and version. Check both directions for Site Recovery reprotect. DNS and routes must work
**after failover** too.

## Storage

Check the compatibility information for your source and target storage, along with policies
and disk types. Make sure the required target hosts can access every disk. Test with one VM.
For vSAN, also check policy, free space and health. See
[vSAN storage](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/using-vsphere-replication-with-vsan-storage.html).

## More Than One Target

Don't assume that one VM can replicate to several sites. Check whether your exact version and
mode support it. If it does, measure the extra bandwidth and storage, and test **each**
recovery path. The old three-target limit had no confirmed source.

## Encryption and Key Providers

Enhanced replication requires network encryption. Replicated encrypted VMs also need a
working key provider at the recovery site. For a native key provider, **both sites need the
same provider ID**. See [encrypted VMs](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/replicating-encrypted-virtual-machines.html).

---

## See also

- [vSphere Replication — How It Works](../how-it-works/)
- [vSphere Replication — Deploy](../../deploy/)
