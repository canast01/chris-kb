---
tags:
  - operations
  - vmware
  - vsan
  - vsphere-8
description: "Upgrade a vSAN cluster in the right order, keep drivers and firmware right, and move to the Express Storage Architecture."
---
# vSAN — Install & Upgrade

<div class="kb-summary">
Upgrade a vSAN cluster in the right order, keep drivers and firmware right, and move to the Express Storage Architecture (ESA).

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

vSAN is part of ESX. So you upgrade the hosts, and vSAN comes with them. Only the **disk format** is a step of its own, at the end.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Health green,\nno resync, backup"
b: "vCenter"
c: "One host"
e: "Resync finished,\nhealth green?" {shape: diamond}
f: "Some days later:\ndisk format"
s: "Stop, find the cause"
a -> b
b -> c
c -> e
e -> c: "next host"
e -> s: "no"
e -> f: "all hosts done"
```

New cluster? See [Deploy](../deploy/index.md). With VCF or VxRail, **don't do these steps by hand**: SDDC Manager or VxRail Manager does the upgrade.

## Before you begin

- [ ] **Health:** Cluster → Monitor → vSAN → **Skyline Health** is green, and *Resyncing Objects* is empty
- [ ] **Backup** of the VMs on other storage, and a file backup of vCenter
- [ ] **Hardware:** controllers, disks, drivers and firmware are listed for the **new** version in the [Broadcom Compatibility Guide](https://compatibilityguide.broadcom.com/)
- [ ] **Path:** to vSAN 9.0, all hosts must be on 8.0 or later. To vSAN 8.0, on 7.0 or later. See [KB 326926](https://knowledge.broadcom.com/external/article/326926)
- [ ] **Space:** the cluster has room for one host less
- [ ] DRS is *Fully Automated*, so that VMs move away by themselves
- [ ] An approved change window

## Are There Enough Hosts?

| Cluster | While one host is down |
|---|---|
| **3 hosts** | VMs run, but data has **one copy less**. vSAN can't rebuild it elsewhere |
| **4 or more** | With RAID-1 and enough space, you can move all data away first |
| **2 hosts + witness** | VMs run on the other host. Check the witness first |

A normal cluster needs at least three hosts, also with ESA. Broadcom recommends four. Older versions of this page gave other numbers. They were wrong.

**Don't lower the storage policy for the upgrade.** That removes copies of your data at the worst moment.

## Upgrade Steps

1. **Upgrade vCenter first.** See [vCenter](../../vcenter/operations/install-upgrade.md).
2. In **Cluster → Updates → Image**, set the new ESX version, the vendor add-on and the firmware add-on.
3. Click **Run Pre-Check**, and repair what it finds. For vSAN, also **Hosts → Hardware Compatibility → Run Checks**.
4. Choose what happens to the data:

    | Mode | What it means |
    |---|---|
    | **Ensure data accessibility** | The default, and fast. But **if another disk or host fails now, you can lose data** |
    | **Full data migration** | All data moves away first. Safe, but slow. It needs space and one host more |
    | **No data migration** | **Don't use it.** VMs can stop |

5. Upgrade **one host**. Look at everything before you go on.
6. Wait until **the resync has finished** and health is green. Then the next host.
7. Let Lifecycle Manager do the rest. It also takes one host at a time.

**The same error twice? Stop.** Don't try the next host.

On a host, these only read:

```bash
esxcli system version get
esxcli vsan health cluster list
esxcli vsan debug object health summary get
esxcli vsan debug resync summary get
```

Sources: [Before you upgrade](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/upgrading-the-vsan-cluster/before-you-upgrade-vsan.html), [Upgrade the hosts](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/upgrading-the-vsan-cluster/upgrading-esxi-hosts.html), [KB 326927](https://knowledge.broadcom.com/external/article/326927).

## The Last Step: Disk Format

!!! danger "You can't go back after this"
    When the disk format is new, the hosts can't return to the old version, and older hosts can't join. Wait some days until you're sure.

It only changes some metadata, and takes a few minutes. No data moves.

1. **All** hosts are upgraded, and **none** is in maintenance mode.
2. Nothing is resyncing, and all disks are healthy.
3. Cluster → Configure → vSAN → **Disk Management → Pre-check Upgrade**.
4. Then **Upgrade**.

Source: [About the disk format](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/upgrading-the-vsan-cluster/about-the-virtual-san-disk-format.html).

## Drivers and Firmware

A wrong driver or firmware for the disk controller can cause slow or lost disks.

- Put the **hardware support manager** of your server vendor (Dell, HPE, Lenovo) into vCenter. Then one image has ESX, drivers **and** firmware
- **Without it**, Lifecycle Manager can't see the firmware. Check it by hand
- This only works with **images**. With baselines there's no firmware and no vSAN hardware check. In vSphere 9, baselines are deprecated
- Don't install a newer driver only because it's newer. Take the one in the list

Sources: [Firmware updates](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/managing-host-and-cluster-lifecycle/using-images-to-install-and-update-esxi-hosts-and-clusters/firmware-updates.html), [Hardware check for vSAN](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/managing-host-and-cluster-lifecycle/hardware-compatibility-checks/cluster-level-hcl-checks.html).

## Move from OSA to ESA

*OSA* is the older design, with disk groups. *ESA* is the new one, only with NVMe. **You can't switch a cluster from one to the other.** You need a new ESA cluster, and then you move the VMs.

| Way | Good to know |
|---|---|
| **New hosts** | Make an ESA cluster next to the old one, and move the VMs with vMotion. The simplest way |
| **Use the old hosts again** | Empty some hosts, build a small ESA cluster with them, move VMs, and so on. **The disks are erased**, and there's less protection for a time |
| **VCF 9.1** | A new way without extra hosts: the clusters can share their storage during the move |

The hosts must be right for ESA, which many older ones aren't. Compare them with the [ESA hardware list](https://compatibilityguide.broadcom.com/pages/vsan-esa-readynode-hardware-guidance).

Sources: [KB 432894](https://knowledge.broadcom.com/external/article/432894), [Broadcom's blog on VCF 9.1](https://blogs.vmware.com/cloud-foundation/2026/11/20/migrate-from-vsan-osa-to-vsan-esa-in-vcf-9-1-without-extra-hardware/).

## Verify

- [ ] All hosts show the **same** build
- [ ] Skyline Health is green, and nothing is resyncing
- [ ] No object has *reduced redundancy*
- [ ] No host is still in maintenance mode, and HA and DRS are on
- [ ] A test VM moves to another host, and the app owners are happy
- [ ] Last night's backup worked

Nothing here was run on a production system.

## See also

- [Going back after an upgrade](../../../reference/upgrade-readiness/rollback-planning.md)
- [vSAN — Health Checks](health-checks.md)
- [vSAN — Common Issues](../troubleshooting/common-issues.md)
