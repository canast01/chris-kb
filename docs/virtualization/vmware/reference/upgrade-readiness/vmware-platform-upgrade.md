---
tags:
  - upgrade
  - vmware
  - reference
description: "The right order to upgrade a whole VMware platform: operations tools, vCenter, NSX, ESX hosts, vSAN and VMs."
---
# VMware — Upgrade the Whole Platform

<div class="kb-summary">
The order of all parts, and what to check before you go to the next one.

*Applies to: vSphere 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Who manages\nthe versions?" {shape: diamond}
v: "VCF: follow\nSDDC Manager"
x: "VxRail: follow\nVxRail Manager"
o: "Nobody: use the\norder below"
q -> v
q -> x
q -> o
```

!!! danger "VCF and VxRail"
    Don't upgrade single parts by hand. The product knows the right versions and order, and you can lose support if you mix them.

## Before you begin

- [ ] [Plan](upgrade-planning.md), [compatibility](compatibility-review.md) and [way back](rollback-planning.md) are done
- [ ] [The last checks](pre-upgrade-checklist.md) are green
- [ ] It worked in a test system or on the least important cluster

## The order without VCF

| Step | Part | Go on when |
|---|---|---|
| 1 | Backup, monitoring and other tools that must support the target first | They work with the **old** version too |
| 2 | Operations products (Aria Operations), if you use them | They still collect data |
| 3 | **vCenter** | You can sign in, and all hosts are connected |
| 4 | **ESX hosts**, one after the other | The cluster is healthy after **each** host |
| 5 | Distributed switch version | All hosts of the switch are new |
| 6 | vSAN disk format | All hosts are new, and health is green |
| 7 | VMware Tools, then VM hardware version | Later, in small groups |

**Where does NSX go?** It depends on the versions, so look at the [Interoperability Matrix](https://interopmatrix.broadcom.com/) for each step in between. The inner order of NSX is in [NSX Upgrade Readiness](nsx-upgrade.md).

**Site recovery and replication** must match on both sites. Plan both sites together.

In **VCF 9.1**, the order is: NSX Managers, vCenter, ESX hosts, Edge nodes, distributed switch, vSAN disk format.

## Hosts, one at a time

1. Check that nothing is resyncing in vSAN, and that the cluster has room.
2. Put the host in maintenance mode. For vSAN, choose:

    | Choice | When |
    |---|---|
    | *Ensure accessibility* | Normal for a short upgrade. **During it, some data has one copy less** |
    | *Full data migration* | Safer, but slow, and it needs much free space |
    | *No data migration* | Not for this. VMs can stop |

3. Upgrade with vSphere Lifecycle Manager. **vSphere 9 uses images, and not baselines,** so change the cluster to an image first.
4. After the restart, check version, network, storage paths and alarms.
5. End maintenance mode. **Wait until vSAN has finished** before the next host.

Do the first host by hand and look at everything. After that, Lifecycle Manager can do the others.

**Stop if the same error comes twice.** Find the cause first.

## What you can't undo

- The distributed switch version
- The vSAN disk format
- The VM hardware version

So wait with these three until everything else has worked for some days.

## Verify

- [ ] All parts show the target version, and every cluster has only **one** build
- [ ] vSphere HA and DRS are on, and a test VM can move
- [ ] vSAN and NSX are healthy
- [ ] Last night's backup worked, **and a test restore too**
- [ ] Monitoring gets data from everything
- [ ] The app owners have tested
- [ ] The [versions](../inventory/version-inventory.md) are written down, and snapshots are deleted

Then write down [what you learned](upgrade-lessons-learned.md).

Nothing here was run on a production system.

Sources: [Interoperability Matrix](https://interopmatrix.broadcom.com/),
[vSphere 8 to 9.1](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-your-vsphere-foundation-to-9-1/upgrade-to-91-from-vsphere-8-and-aria-8-environments%281%29.html),
[VCF 9.1: plan the upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/deployment/upgrading-cloud-foundation/upgrade-the-management-domain-to-vmware-cloud-foundation-5-2/plan-an-upgrade.html),
[NSX 4.2 upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/upgrade-guide/upgrading-nsxt.html)
