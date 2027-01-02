---
tags:
  - deployment
  - vsan
  - vmware
  - vsphere-8
search:
  boost: 1.5
description: "Build a vSAN cluster step by step: hardware check, hosts, network, turning on vSAN, storage policies, and a real failure test."
---
# vSAN Deployment

<div class="kb-summary">
Check the hardware, prepare hosts and network, turn on vSAN, then test what happens when a host fails.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
h: "1. Check hardware,\nESA or OSA"
e: "2. Hosts and vCenter"
n: "3. vSAN network"
v: "4. Turn on vSAN"
p: "5. Policy and services"
t: "6. Test a failure,\nthen use it"
h -> e -> n -> v -> p -> t
```

**With VCF,** the installer does most of this. **With VxRail,** use its own wizard.

## Before you begin

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: How to Build a VMware vSAN Express Storage Architecture Cluster — Step by Step](https://www.youtube.com/watch?v=RDauebK14Nw){ .md-button }
<!-- /video-link -->

- **Access:** *Administrator* in vCenter, and the root password of the hosts
- **Hosts:** at least three. **Four are better,** because vSAN can then repair itself after a failure
- **Two hosts, or two sites?** You also need a [witness](../operations/stretched-and-two-node.md)
- **Ready:** addresses and a VLAN for vSAN, and a license

!!! danger "vSAN erases the disks that you claim"
    Compare the serial numbers first. You can't undo it.

## 1. Check the Hardware

**Choose the type first.** You can't change a cluster from OSA to ESA later. You [build a new one](../operations/install-upgrade.md#move-from-osa-to-esa).

| | ESA | OSA |
|---|---|---|
| Disks | Only NVMe, certified for ESA | Cache disk + capacity disks |
| Network | 25 Gbps or more. 10 is the minimum | 10 Gbps for all-flash |
| Choose it for | New servers | Older servers |

- [ ] Server, **controller, each disk model and its firmware** are in the [vSAN compatibility guide](https://compatibilityguide.broadcom.com/)
- [ ] All hosts are the same
- [ ] ESXi has its **own** start disk. Not a vSAN disk, a USB stick or an SD card
- [ ] Every host has two network cards for vSAN, on two switches

A part that isn't in the guide is the most common reason for trouble later. Replace it now.

Source: [Broadcom, network requirements](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/requirements-for-creating-a-virtual-san-cluster/network-requirements.html).

## 2. Hosts and vCenter

1. [Install ESXi](../../esxi/deploy/index.md) on each host.
2. [Install vCenter](../../vcenter/deploy/index.md), if you don't have one. **No other storage yet?** The installer of vCenter can make a small vSAN datastore on the first host.
3. Make a cluster with DRS. **Leave HA off for now.**
4. Add the hosts, and check that all have the same [time servers](../../esxi/operations/host-settings.md#set-the-time). vSAN warns if a host is more than 60 seconds away from vCenter ([KB 326424](https://knowledge.broadcom.com/external/article/326424)).

**Quickstart** (cluster → Configure → Quickstart) can do steps 2 to 4 of this page for you. Then always use Quickstart for new hosts too. It stops working if you change its network by hand.

## 3. The vSAN Network

1. [Make a distributed switch](../../vcenter/operations/clusters-and-network.md#make-a-distributed-switch), and a port group with the VLAN for vSAN.
2. On **each** host, [add a VMkernel adapter](../../esxi/operations/network.md#add-a-vmkernel-adapter) with the service **vSAN**.
3. Do other things use the same cards? Turn on **Network I/O Control** on the switch, and give vSAN *High* shares.
4. Test from each host to every other one:

```bash
vmkping -I vmk2 <vsan-address-of-other-host>
# Only with MTU 9000
vmkping -I vmk2 -d -s 8972 <vsan-address-of-other-host>
```

**MTU 9000 is optional.** It helps a little, but only if **every** switch port on the way has it. If you aren't sure, use 1500.

## 4. Turn On vSAN

1. **HA must be off:** cluster → Configure → vSphere Availability ([KB 327002](https://knowledge.broadcom.com/external/article/327002)).
2. Cluster → **Configure → vSAN → Services**. Choose the type: *Single site*, *Two node* or *Stretched*.
3. Choose **vSAN ESA**, if your hosts can do it.
4. **Encryption:** if you need it, turn it on now. With data in the cluster, it takes much longer. It needs a [key provider](../security/encryption.md).
5. **Claim the disks.** Look at each one. With OSA, the fast disk is for the cache.
6. *Finish*, and wait.
7. Turn **HA** back on.

```bash
# On any host. All hosts must be in the list
esxcli vsan cluster get
```

**Is a host missing from the list?** It's almost always the network. Repeat the test from step 3.

Source: [Broadcom, turn on vSAN](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/creating-a-virtual-san-cluster/enabling-virtual-san/enable-virtual-san.html).

## 5. Policy and Services

1. Open **Monitor → vSAN → Skyline Health**. Fix every red and yellow line now.
2. Make the [storage policies](../operations/storage-policies.md). The page shows how many hosts each one needs.
3. Turn on the [performance service](../operations/cluster-services.md#performance-service).
4. With four hosts or more: *Configure → vSAN → Services → Reservations and Alerts*, turn on both reserves. vSAN then keeps space free for repairs.
5. Set up an alarm for 70% full.

## 6. Test a Failure

**Only while the cluster has no real machines.** Maintenance mode isn't a failure test, because it moves everything away first.

1. **Monitor → vSAN → Proactive Tests:** run the *VM creation* test and the *network* test.
2. Put a test machine on the cluster, and start a long copy in it.
3. **Turn off one host hard,** with its iDRAC or iLO.
4. HA restarts the machines of this host on another one. The copy on the other hosts goes on.
5. *Monitor → vSAN → Virtual Objects* shows *Reduced availability*. That's right.
6. Start the host again, and [watch the resync](../operations/procedures.md#watch-a-resync) until it reaches zero.

Write down the response time and speed now. Later you can compare.

Source: [Broadcom, proactive tests](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-monitoring/monitoring-vsan-skyline-health/proactive-tests-on-vsan-cluster.html).

## Verify

- [ ] Skyline Health is green, with the hardware checks
- [ ] All hosts are in the list of `esxcli vsan cluster get`
- [ ] The test machine is *Compliant*
- [ ] The failure test worked, and HA is on
- [ ] At least 30% is free
- [ ] The [backup](../operations/backup-restore.md) includes the new machines. vSAN isn't a backup

## See also

- [vSAN — Design Standards](../architecture/design-standards.md)
- [vSAN — Procedures](../operations/procedures.md)
- [vSAN — Common Issues](../troubleshooting/common-issues.md)
