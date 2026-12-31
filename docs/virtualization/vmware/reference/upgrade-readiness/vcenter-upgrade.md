---
tags:
  - upgrade
  - vmware
  - reference
description: "Prepare a vCenter upgrade: update or major upgrade, checks, steps, going back and checks after it."
---
# VMware — vCenter Upgrade Readiness

<div class="kb-summary">
Checks and steps for vCenter. It always comes before the ESX hosts.

*Applies to: vSphere 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
o: "Old vCenter"
n: "New vCenter"
x: "Works?" {shape: diamond}
k: "Keep the old one\noff for some days"
b: "New one off,\nold one on"
o -> n: "copy the data"
n -> x
x -> k: "yes"
x -> b: "no"
```

## Update or upgrade?

| | Update (8.0 U2 to 8.0 U3) | Major upgrade (8 to 9) |
|---|---|---|
| How | The same appliance is changed | A **new appliance** takes over the data |
| Going back | Snapshot or restore | Turn the new one off, and the old one on |
| Needs | A little downtime | A second appliance's space, and a temporary IP address |

Newer versions have a third way, with less downtime, which also uses a new appliance.

**While vCenter is down, the VMs keep running.** vSphere HA still works, but you can't move VMs, and DRS and backups stop.

## Before you begin

- [ ] [Compatibility](compatibility-review.md) and [the last checks](pre-upgrade-checklist.md) are done
- [ ] The path from your exact build is in the [Upgrade Path](https://interopmatrix.broadcom.com/) list
- [ ] All hosts are at least at the version that the new vCenter can manage. **vCenter 9 can't manage ESX 7**
- [ ] A backup finished today
- [ ] You know on **which host** the vCenter VM runs, and can sign in to that host directly
- [ ] Linked vCenters: all of them will be upgraded, one soon after the other
- [ ] Backup, site recovery and NSX support the new version

## Steps

1. Pause backups, automation and large moves of VMs.
2. Take the backup, and the snapshot if you use one. For linked vCenters, [all at the same time, turned off](https://knowledge.broadcom.com/external/article/313886/vmware-vcenter-in-enhanced-linked-mode-p.html).
3. Run the check in the installer. **Don't ignore warnings.** Look each one up.
4. Do the upgrade. The details are in [vCenter — Install and Upgrade](../../products/vcenter/operations/install-upgrade.md).
5. Don't touch the old appliance. **Keep it turned off, and never run both.**

## Verify

- [ ] You can sign in with a directory account, and not only as the local administrator
- [ ] The new version and build are shown
- [ ] All hosts are connected, and the VMs are there
- [ ] A test VM can move to another host
- [ ] Permissions, tags and folders are there
- [ ] NSX, backup, monitoring and site recovery are connected again
- [ ] **A new file-based backup works.** The old ones only fit the old version
- [ ] Backups and automation run again

Delete the old appliance and the snapshots only after a few normal working days.

Nothing here was run on a production system.

Sources: [Interoperability Matrix](https://interopmatrix.broadcom.com/),
[vSphere 8 to 9.1](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-your-vsphere-foundation-to-9-1/upgrade-to-91-from-vsphere-8-and-aria-8-environments%281%29.html),
[VCF 9.1: plan the upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-cloud-foundation/upgrade-the-management-domain-to-vmware-cloud-foundation-5-2/plan-an-upgrade.html),
[NSX 4.2 upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/upgrade-guide/upgrading-nsxt.html)
