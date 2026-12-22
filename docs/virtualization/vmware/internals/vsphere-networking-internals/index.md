---
tags:
  - internals
  - vmware
description: "vSphere Distributed Switch separates control plane (vCenter) from data plane (ESXi kernel module). Port group types, NIOC traffic pools, teaming policies..."
---
# vSphere Networking Internals

<div class="kb-summary">
vSphere Distributed Switch separates control plane (vCenter) from data plane (ESXi kernel module). Port group types, NIOC traffic pools, teaming policies, and VMkernel adapter configuration determine performance, redundancy, and isolation for all cluster traffic.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: down

vc: "vCenter\nStores the switch settings" {shape: rectangle}
sw: "Distributed switch on the host\nForwards the traffic" {shape: rectangle}
vm: "VMs in a port group\nfor example VLAN 100" {shape: rectangle}
n0: "vmnic0" {shape: rectangle}
n1: "vmnic1" {shape: rectangle}
ps: "Physical switch\n802.1Q trunk" {shape: rectangle}

vc -> sw: "sends settings"
vm -> sw: "VM traffic"
sw -> n0: "uplink"
sw -> n1: "uplink"
n0 -> ps
n1 -> ps
```

## DVS Architecture

The vSphere Distributed Switch (vDS) splits function across two planes:

**Control plane (vCenter):**
- Stores switch configuration: port groups, VLAN assignments, teaming policies, NIOC settings, security policies.
- Sends the configuration to the ESXi hosts.
- Hosts keep a local copy, so VM traffic continues if vCenter is down.

**Data plane (ESXi kernel module):**
- Forwards the traffic. It runs in the ESXi kernel on every host that's connected to the switch.
- Two VMs on the **same host** and the same port group talk to each other without using the physical network.
- Physical network adapters (vmnics) connect the switch to the physical network as uplinks.

**Host-local cache:**
If vCenter is unavailable, each host keeps forwarding with its local copy of the settings. Port group additions or VLAN changes require vCenter to be reachable.

## Port Group Types

### VM Port Groups

Connect guest VMs to a logical network segment.

| VLAN mode | Configuration | Use case |
|-----------|--------------|----------|
| None | The virtual switch adds no VLAN tag | The physical switch port decides the VLAN |
| VLAN (access) | Single VLAN ID 1–4094 | Standard VM segment isolation |
| VLAN Trunk | Range or list of VLANs | VM running its own virtual switch (NSX, nested vSphere) |
| Private VLAN (PVLAN) | Primary + secondary PVLAN IDs | Granular L2 isolation within a single segment |

### Private VLAN (PVLAN) Modes

PVLAN implements secondary L2 isolation within a primary VLAN. The physical switch must also have PVLAN configured:

| Mode | Inter-VM traffic | External (promiscuous) access |
|------|-----------------|-------------------------------|
| Promiscuous | Can talk to all secondary PVLANs | Yes — typically used for gateway/firewall |
| Isolated | Cannot talk to any secondary PVLAN VM | Only through promiscuous port |
| Community | Can talk to VMs in same community only | Through promiscuous port for outside |

### Uplink Port Groups

Map physical vmnics to DVS uplinks. Teaming and failover policy applied here applies globally unless overridden per VM port group.

## NIOC — Network I/O Control

Network I/O Control (NIOC) version 3 shares out the bandwidth of the physical adapters between types of traffic.

- **Shares** (1 to 100) set the priority. They only matter when an adapter is full.
- **Reservation** is the bandwidth a traffic type is guaranteed.
- **Limit** is the most it can use, even when the adapter is idle.

These are the defaults that **VMware Cloud Foundation** applies. Check your own switch, because a plain vSphere switch can have different values:

| Traffic type | Shares |
|--------------|--------|
| vSAN | High (100) |
| Virtual machines | High (100) |
| Management | Normal (50) |
| NVMe over TCP | Normal (50) |
| Provisioning | Normal (50) |
| Backup (NFC) | Normal (50) |
| vMotion | Low (25) |
| Fault Tolerance | Low (25) |
| iSCSI | Low (25) |
| NFS | Low (25); High if NFS is the cluster's main storage |
| vSphere Replication | Low (25) |

To see your values: select the distributed switch, then **Configure → Resource Allocation → System traffic**.

Source: [Network I/O Control Detailed Design](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/design/design-library/network-designs/network-io-control-design.html).

## Teaming Policies

### Load-Based Teaming (LBT)

In the vSphere Client this is called **Route based on physical NIC load**. It's only available on a distributed switch. See [Broadcom's description](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-1/vsphere-networking/networking-policies/teaming-and-failover-policy/load-balancing-algorithms-for-virtual-switches/route-based-on-physical-nic-load.html).

- **Trigger**: the switch checks every 30 seconds whether an uplink is more than 75% busy.
- **Action**: it moves the VM or VMkernel port with the most traffic to another uplink.
- **Requirement**: no specific physical switch config required (unlike LACP).
- **Limitation**: does not load-balance a single VM's traffic — only distributes different VMs across uplinks.

### IP Hash Teaming

IP hash selects uplink based on a hash of source + destination IP addresses.

- **Requirement**: the physical switch ports must be in a static EtherChannel (`mode on`). For LACP, use a LAG on the distributed switch instead (below).
- **Behavior**: traffic between the same two IP addresses always uses the same uplink.
- **Use case**: a VM that talks to many different IP addresses. It doesn't speed up one large transfer between two addresses.

### Other Teaming Modes

| Mode | Description | Failover behavior |
|------|-------------|------------------|
| Explicit failover order | Active/standby uplinks defined manually | Standby activates only when active fails |
| Route based on originating virtual port | Default; deterministic port-to-uplink mapping | No load rebalancing; simple failover only |
| Route based on source MAC hash | MAC hash selects uplink | More distribution than port-based; no physical switch config |

## LACP Configuration

LACP bundles several physical links into one **link aggregation group (LAG)**. On a distributed switch, you create the LAG and then use it as the uplink for port groups.

| Setting | Options | Notes |
|---------|---------|-------|
| Mode | Active or Passive | Active starts the negotiation; Passive only answers. At least one side must be Active |
| Load balancing | Many methods, based on IP address, TCP/UDP port, VLAN or MAC address | Set the same method on the physical switch |
| Number of ports | Same as the port channel on the physical switch | |

**Limits to know:**

- Each port group can use only **one** LAG for its traffic.
- A distributed switch can have up to 64 LAGs.
- Don't use LACP with software iSCSI multipathing (port binding).
- LACP isn't supported inside a VM, which includes nested ESXi, or with SR-IOV.

Sources: [Configure a Link Aggregation Group](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-networking/configuring-lacp-on-a-vsphere-distrubuted-switch-in-the-vsphere-web-client/configure-a-lag-on-vsphere-distributed-switch-with-the-vsphere-web-client.html) and [Limitations of LACP in VMware vSphere](https://knowledge.broadcom.com/external/article/315347/limitations-of-lacp-in-vmware-vsphere.html).

## VMkernel Adapters

VMkernel adapters carry hypervisor traffic (not VM guest traffic). Each adapter binds to a port group and can have traffic type tagging:

| vmk Traffic Type | Default MTU | Recommended MTU | Notes |
|------------------|------------|----------------|-------|
| Management | 1500 | 1500 | vCenter access, DCUI, SSH |
| vMotion | 1500 | 9000 (jumbo) | Jumbo reduces CPU; requires end-to-end 9000 MTU |
| vSAN | 1500 | 9000 (jumbo) | Jumbo frames are optional. Use them only if the whole path supports them |
| vSphere Replication | 1500 | 1500 or 9000 | Match with replication partner |
| iSCSI | 1500 | 9000 | Must match storage array setting |
| NFS | 1500 | 9000 | Must match NAS setting |
| Fault Tolerance | 1500 | 9000 | FT logging generates high throughput |

MTU must be consistently configured end-to-end: VMkernel adapter → port group → DVS uplink → physical switch port → physical switch → storage/remote target.

## CDP and LLDP

Discovery protocols allow vSphere to identify which physical switch port a vmnic connects to.

| Protocol | Configuration levels | Use with |
|----------|---------------------|----------|
| CDP (Cisco Discovery Protocol) | Listen, Advertise, Both | Cisco switches; works on standard and distributed switches |
| LLDP (Link Layer Discovery Protocol) | Listen, Advertise, Both | Switches from any vendor that supports it; only on distributed switches |

On a distributed switch, you choose one protocol for the whole switch. Discovered data (switch hostname, port, VLAN) is visible in **Host → Configure → Physical Adapters** in vSphere Client.

## NSX Integration

NSX 4.x runs on the **vSphere Distributed Switch, version 7.0 or later**. The older NSX switch (N-VDS) isn't supported on ESXi hosts from NSX 4.0.0.1. See the [release notes](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-0/release-notes/vmware-nsx-4001-release-notes.html).

**What happens when you prepare a cluster for NSX:**

1. You connect vCenter to NSX Manager and choose the cluster and its distributed switch.
2. NSX Manager installs the NSX software on each host.
3. The physical adapters stay on the distributed switch, and so do your existing port groups.
4. Each host gets one or more tunnel endpoints (TEPs) for overlay traffic.
5. NSX segments appear in vCenter as port groups that VMs can use.

If you still run NSX-T 3.x with N-VDS on ESXi hosts, move them to the distributed switch before you upgrade to NSX 4.x.

---

## See also

- [NSX Data Plane — Internals](../nsx-data-plane/)
- [vSphere Networking — Internals](../vsphere-networking/)
- [NSX — Architecture](../../products/nsx/architecture/)
