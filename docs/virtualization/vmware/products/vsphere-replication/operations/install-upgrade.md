---
tags:
  - operations
  - vmware
  - vsphere-replication
description: "How to plan vSphere Replication installations and upgrades, and move to the 9.1 appliance."
---
# vSphere Replication — Install and Upgrade

<div class="kb-summary">
How to plan vSphere Replication installations and upgrades, and move to the 9.1 appliance.

*Applies to: vSphere Replication 9.0.x*
</div>

```d2
direction: down

check_your_versions: "Check your versions" {shape: rectangle}
choose_a_supported_path: "Choose a supported path" {shape: rectangle}
back_up_both_sites: "Back up both sites" {shape: rectangle}
upgrade_in_order: "Upgrade in order" {shape: rectangle}
check_every_replication: "Check every replication" {shape: rectangle}

check_your_versions -> choose_a_supported_path
choose_a_supported_path -> back_up_both_sites
back_up_both_sites -> upgrade_in_order
upgrade_in_order -> check_every_replication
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

!!! warning "The separate appliance is deprecated in 9.1"
    Version 9.1 uses a combined **Protection and Recovery** appliance for vSphere
    Replication and Site Recovery. **You can't upgrade a separate 9.0.2 appliance to 9.1
    in place with an ISO.** Check [Broadcom's transition article](https://knowledge.broadcom.com/external/article/444864/vcf-protection-and-recovery-91-transitio.html).

## Check Before You Start

- Compatibility of **both sites'** vCenter, ESXi, replication and Site Recovery versions
- The release notes, known issues and upgrade order for your exact path
- Replication health, backups, certificates, DNS, time, storage and network access
- Any plug-ins, scripts and recovery plans that use the old appliance
- A tested backup and recovery plan. Don't rely only on an appliance snapshot

## Installation

Use one vSphere Replication appliance for each vCenter. Check the size and limits before
you add servers. Use the product's installer and setup pages, approved certificates, and
accounts with the right roles. Keep passwords out of templates, tickets and commands.
For a new setup, start with the
[9.1 install guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/protection-and-recovery-installation.html).

## Move from 9.0.2 to 9.1

Broadcom says this normally means **converging through 9.0.4**. Its smaller-site method
**deletes active replications**. It's only for setups with very few replications and **no
protection groups or recovery plans**. Don't use it as a general upgrade. Plan how you'll
protect the VMs during any move, and get Broadcom's help if you're unsure.

## Upgrade Process

For a supported upgrade to **9.0**:

1. Start from **8.7 or later**. Earlier versions need another supported path first.
2. Upgrade the **existing appliance** with its management page. Don't replace it with a
   new OVA at the same IP address.
3. Follow Broadcom's order. Its site-by-site plan starts with the protected site. In that
   plan, upgrade extra replication servers **before** each site's appliance.
4. Follow the memory, reconfiguration and reboot steps for your version. After upgrading
   vCenter components, restart the HMS service **where the guide tells you to**.
5. Check every replication, site connection and recovery plan before you continue.

See the [appliance upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/upgrading-vsphere-replication/upgrade-the-vsphere-replication-appliance.html) and
[upgrade order](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/upgrading-vsphere-replication/order-of-upgrading-vsphere-and-vsphere-replication-components.html) guides.

## Move to Enhanced Replication

Version 9.0.3 and later **only support Enhanced**. Check these before moving a legacy
replication:

- Both sites meet the version requirements. Enhanced needs vSphere Replication 9.0.x, and
  vCenter and ESXi 8.0 U2 or later
- Source and target hosts can use the [required ports](../architecture/ports.md#enhanced-replication)
- The VRMS can directly reach the **management networks of every source and target host**
  used for replication
- You've tested one VM, and have enough network and storage capacity

See [Enhanced replication](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/replicating-virtual-machines/enhanced-vsphere-replication.html).

## Verify

- Both sites use supported, expected versions and are connected
- Every expected replication is healthy, recent and using the planned mode
- Recovery plans, permissions, certificates, monitoring and backups work
- A recovery plan test and cleanup worked. **Don't use Recover for this test**

---

## See also

- [vSphere Replication — Health Checks](../health-checks/)
- [vSphere Replication — Common Issues](../../troubleshooting/common-issues/)
- [vSphere Replication — Procedures](../procedures/)
