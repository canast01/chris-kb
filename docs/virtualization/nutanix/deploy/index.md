---
tags:
  - nutanix
  - deploy
description: "Deploy a Nutanix cluster: planning and addresses, network, imaging nodes with Foundation, creating the cluster, first settings, and checks before you put VMs on it."
---
# Nutanix — Deploy

<div class="kb-summary">
From cabling to a cluster that's ready for its first VMs. Plan well: addresses and the redundancy factor are hard to change later.

*Applies to: AOS 7.x · AHV 10.x and 11.x · Foundation 5.11*
</div>

---

## Before you begin

- [ ] The design is decided: number of nodes, redundancy factor, hypervisor. See [Design Standards](../architecture/design-standards/).
- [ ] Hardware, AOS, AHV and Foundation versions fit together, according to the compatibility list on the Nutanix portal.
- [ ] You have a portal account, and the serial numbers are registered.
- [ ] DNS and time servers work. If possible, they aren't on this new cluster.
- [ ] Firewall rules are requested. See [Ports](../architecture/ports/).

```d2
direction: right

a: "1. Plan\naddresses"
b: "2. Cable and\nset up switches"
c: "3. Image nodes\nwith Foundation"
d: "4. Create\nthe cluster"
e: "5. First\nsettings"
f: "6. Test"
g: "7. Prism\nCentral"

a -> b -> c -> d -> e -> f -> g
```

---

## 1. Plan the addresses

| Needed | How many | Rules |
|---|---|---|
| Management port (IPMI, iDRAC, iLO) | One per node | On a separate, protected network |
| Host | One per node | The same subnet as the CVMs |
| CVM | One per node | Fixed addresses. DHCP isn't supported |
| Cluster virtual IP | One | In the CVM subnet |
| Data services IP | One | In the CVM subnet, and **not** the same as the virtual IP. Needed for iSCSI and several services |

- Don't use `192.168.5.0/24` for these networks. Each node uses it inside.
- Keep some addresses free for more nodes.
- Changing CVM addresses later needs downtime.

---

## 2. Cable and set up the switches

- Connect each node to **two** switches, with 10 Gbit/s or more.
- Put hosts and CVMs in the **untagged (native) VLAN** of the switch ports, and guest VLANs as tagged. New nodes don't have a VLAN set, so they can't be found otherwise.
- Start with active-backup. It needs nothing special on the switch. Use LACP only if you set it up on both sides.
- Leave the MTU of the CVMs at **1500**.
- Set the switch ports as edge ports, so they come up at once.
- Finding nodes automatically needs **IPv6 multicast** in that VLAN.

---

## 3. Image the nodes

New nodes usually come with AHV and a CVM. Image them again if you need another version or hypervisor.

!!! danger "Imaging erases all disks of the node"
    Check the serial number of every node you select. Never select a node that belongs to a running cluster.

| Method | When |
|---|---|
| **Foundation on a CVM** | Nodes from the factory, in the same subnet as your computer |
| **Foundation VM** | Empty nodes, or when nodes aren't found. It works through their management ports |
| **Foundation Central** | Many sites, without someone on site |

**With the Foundation VM:**

1. Download the Foundation VM, the AOS package and, if needed, the AHV file from the portal. Compare the checksums.
2. Start the VM on a laptop or server that reaches the management ports and the host network.
3. Open Foundation in the browser. Enter the networks, then find the nodes or add them by management address.
4. Enter the addresses and host names, and choose the AOS and hypervisor versions.
5. Enter the sign-in for the management ports, and start.
6. Wait until every node is done. If one fails, open its log in Foundation before you try again.

---

## 4. Create the cluster

Foundation can create the cluster in the same run. To do it yourself, sign in to one CVM:

```bash
# Three nodes or more, redundancy factor 2
cluster -s <cvm-ip1>,<cvm-ip2>,<cvm-ip3> create

# Redundancy factor 3 needs five nodes to survive two node failures
cluster -s <cvm-ip1>,<cvm-ip2>,<cvm-ip3>,<cvm-ip4>,<cvm-ip5> --redundancy_factor=3 create

# All services must be UP
cluster status
```

Then set the names and addresses:

```bash
ncli cluster edit-params new-name=<cluster-name>
ncli cluster set-external-ip-address external-ip-address=<virtual-ip>
ncli cluster add-to-name-servers servers="<dns1>,<dns2>"
ncli cluster add-to-ntp-servers servers="<ntp1>,<ntp2>"
```

---

## 5. First settings

Open `https://<virtual-ip>:9440`, sign in as `admin`, and choose a new password. Then:

- [ ] **Passwords:** change `nutanix` and `root` on CVMs and hosts, and the management ports. See [Authentication](../security/authentication/).
- [ ] **Time:** all nodes show the same, correct time. If a CVM's clock is ahead, call support. Don't set it back yourself.
- [ ] **Data services IP:** in **Settings → Cluster Details**.
- [ ] **Alert mail:** set the mail server and recipients, and send a test.
- [ ] **Pulse:** turn it on, so support sees problems early.
- [ ] **High availability:** go to **Settings → Manage VM High Availability** and turn on **Enable HA Reservation**, so that memory stays free for a host failure.
- [ ] **Storage container:** one container for VMs is enough for most clusters. Compression is on by default.
- [ ] **Networks:** create one for each guest VLAN, for example `acli net.create vlan100 vlan=100`.
- [ ] **License:** apply it within the first weeks.
- [ ] **Directory, certificate and hardening:** follow the [Security](../security/) pages.

---

## 6. Test before you use it

```bash
ncc health_checks run_all
ncli cluster get-domain-fault-tolerance-status type=node
```

Then try the failures now, while no one depends on the cluster:

- [ ] Create a test VM and check its network in each VLAN.
- [ ] Move it to every host.
- [ ] Unplug one network cable per node. The VM must keep its connection.
- [ ] Turn off one switch. Everything must keep running.
- [ ] Turn off the host that runs the test VM. It must start on another host. Turn the host on, and wait until Data Resiliency is **OK** before the next test.
- [ ] Check that you received an alert mail for these tests.
- [ ] Back up and restore the test VM.

---

## 7. Connect Prism Central

Deploy a new Prism Central or connect to the one you have. Think first about which one, because you can't easily change it. See [Integrations](../architecture/integrations/). Then turn on its [backup](../operations/backup-restore/).

---

## If something goes wrong

| Problem | Check |
|---|---|
| Nodes aren't found | IPv6 multicast, the native VLAN, and that the node isn't in a cluster already. Or add them by address |
| Imaging fails at the start | The management port's address and password, and other sessions open on its console |
| Creating the cluster fails | CVMs can't reach each other, versions differ, or the time differs |
| Services don't start | `cluster status`, then `/home/nutanix/data/logs/genesis.out` |

---

## Keep these records

Outside the cluster: all addresses, serial numbers, versions, switch ports, the test results, and where the passwords are kept.

---

## Sources

- [Network requirements](https://portal.nutanix.com/page/documents/details?targetId=Field-Installation-Guide:fie-network-requirements-c.html)
- [Image factory nodes](https://portal.nutanix.com/page/documents/details?targetId=Field-Installation-Guide-v5_11:fie-foundation-cluster-imaging-t.html) and [bare-metal nodes](https://portal.nutanix.com/page/documents/details?targetId=Field-Installation-Guide:fie-cluster-image-foundation-t.html)
- [AHV networking best practices](https://portal.nutanix.com/page/documents/solutions/details?targetId=BP-2071-AHV-Networking)

## See also

- [Nutanix — Design Standards](../architecture/design-standards/)
- [Nutanix — Hardening](../security/hardening/)
- [Nutanix — Health Checks](../operations/health-checks/)
