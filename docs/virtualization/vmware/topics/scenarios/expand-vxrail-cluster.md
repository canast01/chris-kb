---
tags:
  - scenarios
  - vmware
  - vxrail
description: "Add a node to a VxRail cluster: check that it matches, prepare the network, add it with VxRail Manager, and check vSAN."
---
# Expand a VxRail Cluster

<div class="kb-summary">
Add a node with the VxRail wizard, not by hand. Check first that the node matches the cluster, and that the network is ready.

*Applies to: VxRail 8.0.x, checked against Dell's VxRail 8.0 administration guide and Broadcom's support articles*
</div>

VxRail Manager finds new nodes on the network and sets them up for you. You can add up to **six nodes at once**. A vSAN cluster can have 3 to 64 nodes.

```d2
direction: down

a: "Does the node match\nthe cluster?" {shape: diamond}
b: "Stop. Ask Dell\nor your partner"
c: "Prepare IP addresses,\nDNS and switch ports"
d: "Is the cluster healthy?" {shape: diamond}
e: "Fix it first"
f: "Rack the node\nand power it on"
g: "Add it in the\nVxRail wizard"
h: "Was the cluster changed\nafter it was built?" {shape: diamond}
i: "Keep the node in\nmaintenance mode and\nadd the same settings"
j: "Check vSAN, NSX\nand backup"

a -> b: no
a -> c: yes
c -> d
d -> e: no
e -> d
d -> f: yes
f -> g
g -> h
h -> i: yes
i -> j
h -> j: no
```

## Step 1: Check that the node matches

Dell's administration guide gives these rules:

| Check | Rule |
|---|---|
| **Software** | All nodes run the same VxRail version. It must also be new enough for the newest node model |
| **Processor** | Intel nodes only join Intel clusters, and AMD nodes only join AMD clusters |
| **Disks** | Don't mix hybrid nodes with all-flash or all-NVMe nodes |
| **Network** | Don't mix 10 GbE and 25 GbE in one cluster |
| **Hardware** | Model, memory, processor and drives match the other nodes |

Not sure about a model? **Ask Dell before you buy it.**

## Step 2: Prepare the network

- Free IP addresses for the new host: management, vMotion and vSAN. If NSX is used, also its tunnel addresses
- DNS records for the new host name, forward and reverse
- Switch ports with the **same VLANs and MTU** as the other nodes
- **IPv6 multicast** on the VLAN that the nodes use to find each other. VxRail Manager needs it to discover the node

## Step 3: Check the cluster

Don't start if any of these is wrong:

- [ ] vSAN **Skyline Health** has no red items, and nothing is resyncing
- [ ] No VxRail upgrade or other cluster work is running
- [ ] You have a recent vCenter backup, and a change window
- [ ] The licenses cover the extra host

## Step 4: Add the node

1. Rack and cable the node, then power it on.
2. In the vSphere Client, select the cluster. Open the **VxRail** section of the **Configure** tab, and find the page for hosts. The menu names depend on your version.
3. Wait for the new node to appear. Compare its **serial number or service tag** with the label on the box.
4. Start the wizard to add it. Enter the names, addresses and passwords.
5. Let the checks run. **Fix every error before you continue.**
6. Follow the job to the end. Don't restart anything while it runs.

!!! danger "Don't add the node by hand"
    Don't add it with vCenter's **Add Hosts**, and don't install or patch ESXi yourself. VxRail has its own process, and only builds that come through VxRail are supported ([KB 378865](https://knowledge.broadcom.com/external/article/378865)).

**The node doesn't appear?** Check the cables, the switch ports, the VLAN and IPv6 multicast. If they're all right, contact Dell support.

## Step 5: Add the settings that changed later

If someone changed the cluster after it was built, the new node doesn't get those changes on its own. Dell's rule: **put the new node in maintenance mode, and add the same settings by hand.**

Look for extra software packages (such as NSX or RecoverPoint), jumbo frames, vSAN encryption, external storage, an extra distributed switch, a stretched cluster, and security hardening.

With NSX, check whether the cluster has a transport node profile. If it does, NSX prepares new hosts on its own ([NSX host preparation guide](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-1/installation-guide/host-transport-nodes/preparing-esxi-hosts-as-transport-nodes/transport-node-profile.html)).

## Step 6: Check vSAN

A new node starts empty. To spread existing data, switch on **automatic rebalance** in the vSAN settings ([vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf)). It adds storage traffic, so choose a quiet time.

On the new host, check that it sees the whole cluster:

```bash
# The member count must match the number of hosts
esxcli vsan cluster get

# Health checks, as seen from this host
esxcli vsan health cluster list
```

## Verify

- [ ] The new host is connected, and isn't in maintenance mode
- [ ] VxRail shows the node as healthy, with the same version as the others
- [ ] Skyline Health has no new warnings
- [ ] A test VM can move to the new host and back, and still has its network
- [ ] NSX shows the host as **Success**, if NSX is used
- [ ] Monitoring, backup and the inventory include the new host

## See also

- [VxRail Cluster Expansion](../../products/vxrail/operations/cluster-expansion.md)
- [Capacity planning](capacity-planning.md)
- [VxRail upgrade failure](vxrail-lcm-upgrade-failure.md)
- [Scenarios](index.md)
