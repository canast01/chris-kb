---
tags:
  - scenarios
  - vmware
  - esxi
description: "Add a new ESXi host safely: check the hardware, install, join it in maintenance mode, set up networks and storage, then use it."
---
# Add an ESXi Host to a Cluster

<div class="kb-summary">
Join the new host in maintenance mode, finish its network and storage, test it, and only then let VMs run on it.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Is it a VxRail cluster?" {shape: diamond}
b: "Use the VxRail wizard"
c: "Check hardware, version,\naddresses and licenses"
d: "Install ESXi.\nSet IP, DNS and time"
e: "Add it to vCenter in\nmaintenance mode"
f: "Add networks:\nvMotion and vSAN"
g: "Match the cluster's\nimage and settings"
h: "Do all tests pass?" {shape: diamond}
i: "Fix it. Stay in\nmaintenance mode"
j: "Leave maintenance\nmode"
k: "Move one test VM"

a -> b: yes
a -> c: no
c -> d
d -> e
e -> f
f -> g
g -> h
h -> i: no
i -> h
h -> j: yes
j -> k
```

**VxRail?** Stop here, and [use the VxRail wizard](expand-vxrail-cluster.md).

!!! warning "Keep the host in maintenance mode until step 6"
    As soon as a host with no finished network is in a DRS cluster, VMs can start on it. They may then lose their network or storage.

## Step 1: Check before you install

- [ ] The server, network cards and storage controller are in Broadcom's compatibility guide
- [ ] The processor fits the cluster. If it's newer, check the cluster's EVC setting
- [ ] The ESXi version and patch level **match the other hosts**
- [ ] IP addresses are reserved, and DNS works forward and reverse
- [ ] The switch ports have the same VLANs and MTU as the other hosts
- [ ] The licenses cover the extra cores
- [ ] The shared storage is presented to the new host, for clusters that use it

## Step 2: Install ESXi

Use the same image as the other hosts, with the server maker's drivers. In the console menu, set the IP address, VLAN, DNS servers and full host name.

## Step 3: Add it to the cluster

1. In the vSphere Client, right-click the cluster and select **Add Hosts**.
2. Enter the full host name and the root password. **Compare the certificate thumbprint** with the one on the host's console.
3. **If the wizard asks about the image**, keep the cluster's current image. If you import the new host's image instead, it replaces the image for the whole cluster, and the other hosts no longer match ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)).
4. Finish. Check that the host is in **maintenance mode**.

If your cluster was built with **Quickstart**, and nobody changed its network by hand, you can use Quickstart to add hosts too. It copies the network settings and can claim the disks ([vSAN 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsan/vsan/vmware-vsan-8-0.pdf)).

**Configuration Profiles:** if the cluster uses them, the new host must not have a distributed switch, NSX or a host profile yet ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)). It also needs a new enough ESXi version ([KB 410030](https://knowledge.broadcom.com/external/article/410030)).

## Step 4: Add the networks

1. Go to **Networking**, right-click the distributed switch, and select **Add and Manage Hosts → Add hosts**.
2. Assign the same uplinks as on the other hosts.
3. Add the VMkernel ports on the right port groups:

| Port | Needed for |
|---|---|
| **vMotion** | Moving VMs. Needed on both hosts |
| **vSAN** | Every host in a vSAN cluster |
| **Storage** | iSCSI or NFS, if you use it |

4. Set the time servers on the host: **Configure → System → Time Configuration**.

Test each network from the new host to a working one:

```bash
# Which VMkernel ports are there?
esxcli network ip interface ipv4 get

# With MTU 9000. For MTU 1500, use -s 1472
vmkping -I vmk2 -d -s 8972 <other-host-vsan-ip>
```

**Use the MTU that the cluster already uses.** vSAN doesn't need 9000, but every device on the path must have the same value.

## Step 5: Match the cluster

1. **Image:** on the cluster's **Updates** tab, check compliance. Remediate the new host if it differs.
2. **Settings:** check the host profile or Configuration Profile, if you use one.
3. **vSAN:** go to the cluster, **Configure → vSAN → Disk Management**, and claim the new host's disks. **Claiming erases them**, so check that they're the right ones.
4. **NSX:** if the cluster has a transport node profile, NSX prepares the host on its own. If it doesn't, use **Configure NSX** ([NSX host preparation guide](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-1/installation-guide/host-transport-nodes/preparing-esxi-hosts-as-transport-nodes/transport-node-profile.html)).
5. **License:** go to **Administration → Licensing**, and assign it.

## Step 6: Start using it

Leave maintenance mode when every check below is good. Then move **one test VM** to the host, check its network and storage, and move it back.

## Verify

```powershell
# Compare the new host with the others
Get-Cluster "Prod-Cluster" | Get-VMHost | Sort-Object Name |
  Select-Object Name, ConnectionState, Version, Build, NumCpu, MemoryTotalGB
```

- [ ] The host is connected, with no warnings, and HA is running on it
- [ ] It has the same version and build as the others
- [ ] It sees the same datastores and port groups
- [ ] vSAN Skyline Health is good, and NSX shows **Success**
- [ ] The time is right
- [ ] SSH is off again, if you used it
- [ ] Monitoring, backup of the settings and the inventory include the host

## Common mistakes

- **Forgetting a port group or datastore.** VMs then can't move to the host, or HA can't restart them there
- **Mixing MTU values.** Small packets work and large ones get lost, so the host looks healthy at first
- **Skipping NSX.** VMs on NSX segments lose their network on that host

## See also

- [ESXi Procedures](../../products/esxi/operations/procedures.md)
- [Host patching](host-maintenance-patching.md)
- [NSX host preparation failed](nsx-transport-node-prep-failed.md)
- [Scenarios](index.md)
