---
tags:
  - internals
  - vmware
description: "Since vSphere 7, DRS runs every minute and scores how well each VM runs on its host. The automation level decides whether DRS moves VMs itself or only suggests moves."
---
# DRS Mechanics

<div class="kb-summary">
Since vSphere 7, DRS runs every minute and scores how well each VM runs on its host. The automation level decides whether DRS moves VMs itself or only suggests moves. Predictive DRS extends this with Aria Operations forecasts.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: down

a: "DRS runs\nevery minute (vSphere 7 and later)" {shape: rectangle}
b: "Work out the DRS score\nof each VM on its host" {shape: rectangle}
c: "Would another host be\nbetter, after the cost\nof moving?" {shape: diamond}
r: "Leave out hosts that\nbreak affinity rules" {shape: rectangle}
t: "Is the benefit enough\nfor the migration\nthreshold?" {shape: diamond}
e: "Automation\nlevel?" {shape: diamond}
f: "Move the VM with vMotion" {shape: rectangle}
g: "Show a recommendation\nfor an admin to approve" {shape: rectangle}
j: "Leave the VM where it is" {shape: rectangle}

a -> b
b -> r
r -> c
c -> j: "No"
c -> t: "Yes"
t -> j: "No"
t -> e: "Yes"
e -> f: "fully automated"
e -> g: "manual or partial"
```

## Imbalance Score Calculation

**This changed in vSphere 7:**

| | Before vSphere 7 | vSphere 7 and later |
|---|---|---|
| **How often** | Every 5 minutes | Every minute |
| **What it measures** | How evenly load is spread across hosts | How well each VM runs on its host (the VM DRS score) |
| **What it aims for** | Balanced hosts | VMs that get the resources they need |

DRS works out each VM's score on its current host and on other hosts, and favours the host with the best score. The score shows how efficiently the VM runs. **It isn't a health score**, so a low score doesn't prove something is wrong with the VM.

Sources: [DRS improvements in vSphere 7](https://core.vmware.com/resource/drs-improvements-vsphere-7), [A closer look at the VM DRS score](https://core.vmware.com/resource/closer-look-vm-drs-score) and [VMware's DRS performance paper](https://www.vmware.com/docs/drs-vsphere7-perf).

**Migration threshold:** level 1 is the most conservative and level 5 the most aggressive. The default is 3. A higher level lets DRS move VMs for smaller gains.

## Migration Priorities

Every recommendation gets a priority from 1 to 5. DRS only uses recommendations whose number is **the same as or lower than** the migration threshold.

| Priority | What it means |
|----------|---------------|
| 1 | Must happen, for example to follow an affinity rule or to empty a host that's entering maintenance mode |
| 2 to 5 | Improves how well VMs run. 2 brings the biggest benefit and 5 the smallest |

- At threshold 1 (Conservative), DRS doesn't balance load at all. It only makes the moves that must happen.
- **The automation level decides who makes the move, not the priority.** In partially automated mode, DRS never moves a running VM by itself, whatever the priority.

Sources: [DRS Migration Threshold](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-resource-management/creating-a-drs-cluster/virtual-machine-migration/drs-migration-threshold.html) and [DRS Performance Tuning](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/6-5/performance-best-practices-for-vsphere-6-5/virtual-infrastructure-management/vmware-distributed-resource-scheduler-drs/drs-performance-tuning.html).

## Reservation vs Entitlement

DRS distinguishes between what a VM is *guaranteed* and what it is *entitled to receive*:

| Concept | Definition | DRS impact |
|---------|-----------|-----------|
| Reservation | Hard lower bound on CPU/memory — always guaranteed | Host must have sufficient unreserved capacity to admit VM |
| Limit | Hard upper bound — VM never exceeds this | Limits effective demand used in imbalance calculation |
| Share | Relative weight for CPU/memory contention | Determines entitlement when resources are contested |
| Entitlement | Computed fair allocation based on shares + reservation | DRS balances actual demand vs entitlement per host |
| Memory overhead | VMkernel overhead per VM (VMX process, vMMU, VMCS) | Counted as consumed memory; included in demand |
| Balloon / swap | Memory reclamation signals | Balloon indicates memory pressure; included in demand signal |

A VM with a large CPU reservation inflates the host's committed capacity even if the VM is idle. DRS counts reservations as consumed for admission control purposes but uses actual demand for balance scoring.

## Initial Placement

When you power on a VM, DRS picks a host for it:

1. It leaves out hosts that can't run the VM: hosts in maintenance mode, hosts that break a required rule, and hosts without enough unreserved CPU or memory.
2. It compares the remaining hosts and picks the one where the VM should run best.

In manual mode, DRS shows its suggestion and you choose.

## Predictive DRS

Predictive DRS uses forecasts from Aria Operations (formerly vRealize Operations) as well as live data. It can move VMs **before** a regular busy period starts, for example every morning at 9:00.

To use it, turn on **Predictive DRS** in the cluster's DRS settings **and** set it up in Aria Operations. Normal DRS keeps running as well.

Source: [Edit Cluster Settings](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-resource-management/creating-a-drs-cluster/edit-cluster-settings.html).

## DRS Automation Levels

| Level | When a VM powers on | When a VM is running |
|-------|---------------------|----------------------|
| Manual | DRS suggests a host | DRS suggests moves, and you apply them |
| Partially Automated | DRS picks the host | DRS suggests moves, and you apply them |
| Fully Automated | DRS picks the host | DRS moves VMs itself |

You can give a single VM its own level under **Configure → VM Overrides** on the cluster.

Source: [Edit Cluster Settings](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-resource-management/creating-a-drs-cluster/edit-cluster-settings.html).

## DRS and vSAN Stretched Cluster

**DRS doesn't set up site rules by itself.** You need to create:

1. One host group for each site.
2. One VM group for each site.
3. A VM-Host rule that ties each VM group to its site.

| Rule | Use it for | If the site fails |
|------|------------|-------------------|
| **Should** run on | Most VMs | HA can restart them at the other site |
| **Must** run on | VMs whose data exists at one site only | HA doesn't restart them at the other site |

**After a failed site comes back:** from vSphere 7.0 Update 2, DRS waits until a VM's data has finished copying, then moves the VM back by itself. Older versions can move VMs back too early, which slows them down. On those, use partially automated mode until the copying is done.

Sources: [DRS Awareness of vSAN Stretched Cluster](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-resource-management/creating-a-drs-cluster/drs-awareness-of-vsan-stretched-cluster.html), [design considerations](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/working-with-virtual-san-stretched-cluster/introduction-to-stretched-clusters/vsan-stretched-cluster-design-considerations.html) and the [vSAN Stretched Cluster Guide](https://www.vmware.com/docs/vsan-stretched-cluster-guide).

## Special Cases

**Turning DRS off for one VM:** select the cluster, then **Configure → VM Overrides**, and set the VM's automation level to **Disabled**. DRS then doesn't move it or suggest moves for it. **You have to move it yourself before host maintenance.**

**EVC (Enhanced vMotion Compatibility):** EVC hides newer CPU features so VMs can move between different CPU generations **from the same maker**. Intel and AMD hosts can't share an EVC cluster.

| Change | What happens to running VMs |
|--------|-----------------------------|
| Raise the EVC mode | They can stay on. They get the new features only after a full power off and power on |
| Lower the EVC mode | You must power off any VM that runs at a higher mode |

**Cost of moving:** each vMotion uses CPU and network. DRS takes that into account, so it doesn't move a VM for a very small gain.

Sources: [custom automation level](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-resource-management/creating-a-drs-cluster/set-a-custom-automation-level-for-a-virtual-machine.html), [Change the EVC Mode](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vcenter-and-host-management/migrating-virtual-machines-host-management/cpu-compatibility-and-evc-host-management/change-the-evc-mode-for-a-cluster-host-management.html) and [EVC FAQ](https://knowledge.broadcom.com/external/article/313545/vmware-evc-and-cpu-compatibility-faq.html).

---

## See also

- [HA Deep Dive — Internals](../ha-deep-dive/)
- [Cluster Services — Internals](../cluster-services/)
- [Resource Management — Internals](../vsphere-resource-management/)
