---
tags:
  - operations
  - vcenter
  - vmware
  - vsphere-8
description: "Create a vSphere cluster with HA and DRS, use EVC for different processors, fix HA warnings and create a distributed switch."
---
# vCenter — Clusters and Network

<div class="kb-summary">
Make a cluster, set up HA, DRS and EVC, and move hosts to a distributed switch.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

## Before you begin

- **Access:** *Administrator* on the datacenter
- **Hosts:** the same hardware, version and settings. See [the standard](../../esxi/architecture/design-standards.md#the-standard)
- **Our values:** [Design Standards](../architecture/design-standards.md) says which settings to use, and why

## Make a Cluster

1. Right-click the datacenter → **New Cluster**.
2. Enter the name. Turn on **DRS** and **HA**. For shared local disks, also vSAN.
3. Keep **Manage all hosts with a single image**. In 9.x, it's the only way.
4. Choose the ESXi version, then *Finish*.
5. [Add the hosts](../../../topics/scenarios/add-esxi-host-to-cluster.md).

```powershell
New-Cluster -Name 'CL-LON-PROD' -Location (Get-Datacenter -Name 'DC-LON') `
    -DrsEnabled -DrsAutomationLevel FullyAutomated `
    -HAEnabled -HAAdmissionControlEnabled -HAFailoverLevel 1
```

### HA: how much room to keep free

Cluster → Configure → **vSphere Availability → Edit → Admission Control**:

- **Host failures cluster tolerates:** 1. For more than about 10 hosts, think about 2
- **Define host failover capacity by:** *Cluster resource percentage*. vCenter then works out the number from the hosts. **Don't type in your own percentage:** it becomes wrong when you add a host

**HA counts only reservations,** not what the machines really use. So also check that the real memory fits when one host is missing.

HA needs at least two hosts, shared storage, and the same networks on all hosts. Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/configuring-cluster-settings/configure-admission-control.html).

## HA Shows a Warning

1. Read the message on the host: tab *Summary*.
2. Check DNS, the management network and the datastores of this host.
3. Right-click **the host** → **Reconfigure for vSphere HA**. Machines keep running.

Still there? See [HA admission control](../../../topics/scenarios/ha-admission-control-breach.md) and [KB 409440](https://knowledge.broadcom.com/external/article/409440).

```powershell
Get-Cluster | Select-Object Name, HAEnabled, HAAdmissionControlEnabled, HAFailoverLevel, DrsEnabled, DrsAutomationLevel
```

## Mix Old and New Processors (EVC)

vMotion needs the same processor features. EVC hides the newer ones, so that all hosts look the same. **It doesn't work between Intel and AMD.**

1. Cluster → Configure → **VMware EVC → Edit**.
2. Choose the maker, and the level of the **oldest** host.
3. If the wizard shows a problem, a running machine uses newer features. Switch this machine **off and on again**, or move it away first. A restart inside the machine isn't enough.

**Best time:** when the cluster is new and empty. Raising the level later works while machines run. They get the new features after they're switched off and on.

Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vcenter-and-host-management/migrating-virtual-machines/cpu-compatibility-and-evc/evc-requirements.html).

## Make a Distributed Switch

You set it up once in vCenter, and all hosts use it.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Switch and\nport groups"
b: "2. Host gets one\nnetwork card on it"
c: "3. Move vMotion\nand storage"
m: "4. Move management,\nlast"
e: "5. Move the\nsecond card"
a -> b -> c -> m -> e
```

**Make the switch**

1. *Networking* → right-click the datacenter → **Distributed Switch → New Distributed Switch**.
2. **Version:** the one of your **oldest** host. You can raise it later, but not lower it.
3. **Uplinks:** as many as each host has network cards for it, mostly 2. Keep *Network I/O Control* on.
4. Right-click the switch → **Distributed Port Group → New**, one for each VLAN:

| Setting | Choose |
|---|---|
| Port binding | **Static**. For the network of vCenter itself, also make one with **Ephemeral**. You can use it from a host when vCenter is down |
| Port allocation | Elastic |
| VLAN | The number, for example 20 |
| Security | *Reject* for all three, unless a machine needs it |

**Add the hosts, one at a time**

!!! danger "You can cut off a host"
    Test the console of the server (iDRAC, iLO) first. Do the management network **last**, and always leave one card on the old switch until the new one works.

5. Put the first host in maintenance mode.
6. Right-click the switch → **Add and Manage Hosts → Add hosts**.
7. Give **one** card of the host to *Uplink 1*. Use the same card on every host.
8. Move the VMkernel adapters for vMotion and storage to the new port groups. Test them with [vmkping](../../esxi/operations/network.md#add-a-vmkernel-adapter).
9. Run the wizard again (*Manage host networking*). Move the management adapter, then the second card.
10. Check the host, end maintenance mode, and do the next one.

**iSCSI with port binding?** Then each port group has exactly **one** active uplink, and the other is *unused*.

**Save the switch:** right-click it → **Settings → Export Configuration**. Do it after each change. With this file, you can bring back just the switch, without restoring the whole vCenter.

```powershell
Get-VDSwitch -Name 'VDS-LON-01' | Select-Object Name, Version, NumUplinkPorts, Mtu
Get-VMHost -DistributedSwitch (Get-VDSwitch -Name 'VDS-LON-01') | Select-Object Name, ConnectionState
Get-VDPortgroup -VDSwitch 'VDS-LON-01' | Select-Object Name, VlanConfiguration, PortBinding
```

Source: [Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-networking/basic-networking-with-vnetwork-distributed-switches/manage-networking-on-multiple-hosts-on-a-vsphere-distributed-switch/adding-hosts-to-a-vsphere-distributed-switch.html).

## Verify

- [ ] HA runs on each host, without warnings
- [ ] A test machine can move to **every** host and back
- [ ] Its network works on each host
- [ ] No host has all its cards on one physical switch

## See also

- [vCenter — Design Standards](../architecture/design-standards.md)
- [ESXi — Network Tasks](../../esxi/operations/network.md)
- [vCenter — Procedures](procedures.md)
