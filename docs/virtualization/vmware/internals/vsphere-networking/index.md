---
title: vSphere Networking
tags:
  - internals
  - vmware
description: "vSphere switches, VMkernel adapters, teaming, Network I/O Control, VLANs and TCP/IP stacks, with checked commands and sources."
---

# vSphere Networking — VSS, VDS, VMkernel, and NIOC

<div class="kb-summary">
Comprehensive reference for vSphere networking. Covers the architecture differences between Standard Switches and Distributed Switches, VMkernel adapter types and purposes, networking policies, Network I/O Control (NIOC), VLAN configuration including Private VLANs, multiple TCP/IP stacks, and topology best practices for production environments.

*Applies to: vSphere 7.x / 8.x*
</div>

---

```d2
direction: down

vm: "Virtual machines" {shape: rectangle}
vmk: "VMkernel adapters\nmanagement, vMotion, vSAN, storage" {shape: rectangle}
pg: "Port groups\nVLAN and teaming settings" {shape: rectangle}
sw: "Virtual switch\nVSS on one host, or VDS across many" {shape: rectangle}
nic: "Physical adapters\nvmnic0, vmnic1" {shape: rectangle}
phys: "Physical switches" {shape: rectangle}

vm -> pg: connect to
vmk -> pg: connect to
pg -> sw: belong to
sw -> nic: sends traffic through uplinks
nic -> phys: cabled to
```

## Standard Switch (VSS) vs Distributed Switch (VDS)

A **vSphere Standard Switch (VSS)** is configured per ESXi host. Each host maintains its own switch configuration independently. A **vSphere Distributed Switch (VDS)** is managed centrally from vCenter and spans multiple hosts — the configuration is consistent across all member hosts.

| Feature | VSS | VDS |
|---|---|---|
| Configuration scope | One host | Many hosts in one data center |
| Port group consistency | Manual — must configure on each host | Automatic — defined once, applied everywhere |
| Requires vCenter | No — functions without vCenter | Yes — requires vCenter for config changes |
| NetFlow and port mirroring | No | Yes |
| Network I/O Control (NIOC) | No | Yes |
| Private VLANs (PVLAN) | No | Yes |
| Port binding | Not used | Static (default) or Ephemeral |
| Link Aggregation (LACP) | No | Yes (Enhanced LACP) |
| Health check for uplinks | No | Yes (VLAN/MTU health check) |
| License | Every edition | Not in every edition. It comes with vSphere Enterprise Plus, vSphere Foundation, VCF and vSAN |
| Network Rollback | No | Yes |

**When to use VSS:** Small environments with no vCenter redundancy requirements, edge sites, standalone ESXi hosts that need minimal networking, or as a fallback management switch when vCenter is unavailable.

**When to use VDS:** Any production cluster where operational consistency matters. VDS eliminates configuration drift between hosts and enables advanced capabilities (NIOC, port mirroring, LACP, PVLAN) that VSS cannot provide.

### Migrating VSS to VDS

You can move a host from a VSS to a VDS without losing its connection if it has **at least two physical adapters**.

1. Create the VDS and a port group for each VLAN. Check that the VLAN numbers match.
2. Make sure you can reach the host's console (iLO, iDRAC or similar) in case it loses its network.
3. In the vSphere Client, right-click the VDS and choose **Add and Manage Hosts**.
4. Move **one** physical adapter to the VDS. Leave the other on the VSS.
5. Move a less important VMkernel adapter first, such as vMotion, and test it.
6. Move the VMs and the management adapter, then test again.
7. Move the last physical adapter, and check that both links work.
8. Do one host at a time.

```bash
# Run these on the host before and after the move

# Standard switches, with their port groups and uplinks
esxcli network vswitch standard list

# Distributed switches this host uses
esxcli network vswitch dvs vmware list

# Which switch each VMkernel adapter is on
esxcli network ip interface list
```

```text title="What to look for"
In the last list, a VMkernel adapter on a VDS shows the switch name next to "VDS Name".
One on a standard switch shows "N/A" there, and its port group name.
```

If the host loses contact with vCenter during the change, vSphere normally **puts the old settings back by itself**. If it doesn't, use **Restore Standard Switch** in the host's console menu.

**vCenter's own port group:** if vCenter runs on this VDS, also create a spare port group with **ephemeral** binding. You can then reconnect the vCenter VM from the host while vCenter is down ([Broadcom KB 324492](https://knowledge.broadcom.com/external/article/324492)).

> **VCP-DCV Exam Note:** VSS comes with every edition. VDS needs a license that includes it, and **a vSAN license does**. If vCenter goes down, **traffic on the VDS keeps flowing**, but you can't change its settings until vCenter is back.

---

## VMkernel Adapters

VMkernel (vmk) adapters are the host's own network interfaces — they are used for host-level traffic, not VM traffic. Each vmk adapter has an IP address and is bound to a specific port group or distributed port group.

| VMkernel Service | Purpose | Typical VLAN |
|---|---|---|
| **Management** | Host management, vCenter communication, SSH/DCUI | Dedicated MGMT VLAN |
| **vMotion** | Live migration traffic between hosts | Dedicated vMotion VLAN |
| **vSAN** | vSAN cluster storage traffic | Dedicated vSAN VLAN |
| **iSCSI** | iSCSI storage traffic (software iSCSI) | Dedicated iSCSI VLAN |
| **NFS** | NAS/NFS datastore traffic | Storage VLAN |
| **vSphere Replication** | **Outgoing** replication data, on the source host | Replication VLAN |
| **vSphere Replication NFC** | **Incoming** replication data, on the target host | Replication VLAN |
| **Fault Tolerance (FT) Logging** | FT logging traffic between primary and secondary VMs | Dedicated FT VLAN |
| **Provisioning** | Cold migration, cloning, snapshot traffic | Can share vMotion VLAN |

iSCSI and NFS don't have a service to tick. ESXi uses the VMkernel adapter that can reach the storage, or the ones you bind to the iSCSI adapter.

### Adding a VMkernel Adapter

**In the vSphere Client:** select the host, open **Configure → Networking → VMkernel adapters**, and choose **Add Networking**.

**On the host, for a standard switch:**

```bash
# Add the adapter to an existing port group
esxcli network ip interface add --interface-name vmk1 --portgroup-name "vMotion-PG"

# Give it an IP address
esxcli network ip interface ipv4 set --interface-name vmk1 --type static \
  --ipv4 192.168.10.11 --netmask 255.255.255.0

# Turn on vMotion for it
esxcli network ip interface tag add --interface-name vmk1 --tagname VMotion

# Check
esxcli network ip interface tag get --interface-name vmk1
esxcli network ip interface ipv4 get --interface-name vmk1
```

```text title="What to look for"
Tags: VMotion
The IP address and netmask you set
```

Then test it from another host: `vmkping -I vmk1 <the other host's vMotion IP address>`.

Source: [Broadcom KB 326175](https://knowledge.broadcom.com/external/article/326175).

> **VCP-DCV Exam Note:** A single VMkernel adapter can serve multiple services (e.g., management + vSphere Replication), but this is not recommended for production. vSAN and vMotion should always have dedicated vmk adapters on dedicated VLANs. FT Logging requires very low latency — it must be on its own vmk and ideally a dedicated NIC.

---

## Networking Policies

Networking policies are applied at the port group level (VSS) or distributed port group level (VDS) and define how traffic flows across uplinks.

### Load Balancing Algorithms

| Policy | Description | Requirement |
|---|---|---|
| **Route based on originating virtual port ID** | Default. Each VM is assigned to an uplink at connection time. Simple and low-overhead. | None — works with standard switch ports |
| **Route based on IP hash** | Uses source+destination IP to select uplink. Enables active-active use of all uplinks simultaneously. | A **static** EtherChannel on the physical switch |
| **Route based on source MAC hash** | Uses the VM's MAC address to select uplink. Slightly more balanced than port ID. | None |
| **Use explicit failover order** | Traffic always uses the first active uplink in the defined list. No true load balancing. | None |
| **Route based on physical NIC load** | VDS only. Moves VMs to a less busy uplink when one stays above 75% for 30 seconds. | VDS required |

> **VCP-DCV Exam Note:** **IP hash needs a static EtherChannel** on the physical switch. If only one side is set up, you can lose connections. **LACP only works on a VDS**, where you create a link aggregation group (LAG) and use it as the uplink. **Originating port ID** is the default and needs nothing on the physical switch. All these policies except explicit failover can use every uplink, but only IP hash or a LAG lets **one VM** use more than one at a time. Source: [load balancing algorithms](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-networking/networking-policies/teaming-and-failover-policy/load-balancing-algorithms-for-virtual-switches.html).

### Failover Detection

| Method | How It Works | When to Use |
|---|---|---|
| **Link State Only** | Detects uplink failure only when the physical link goes down (layer 1 failure). | Simple environments, direct-attach scenarios |
| **Beacon Probing** | ESXi sends beacon frames out all uplinks and expects to receive them on other uplinks. Detects failures that link state cannot (e.g., upstream switch failure with port still "up"). | Only with 3 or more uplinks that go to separate switches, and never with IP hash |

> **VCP-DCV Exam Note:** **Beacon probing** is the more comprehensive detection method — it can detect upstream switch or cable failures that do not cause a physical link drop. It needs **at least three uplinks, each to a different physical switch**. With only two, ESXi can't tell which one failed ([Broadcom KB 324536](https://knowledge.broadcom.com/external/article/324536/what-is-beacon-probing.html)). Link status only is the default and suits most sites, especially if the physical switches turn off their own ports when they lose their uplinks.

### Other Policy Settings

- **Notify switches:** When a VM is powered on or vMotioned, ESXi tells the physical switches where the VM is now. Leave it on **Yes**, except for VMs that use Microsoft Network Load Balancing in unicast mode.
- **Failback:** With **Yes** (the default), traffic returns to an uplink as soon as it recovers. With **No**, that uplink stays unused until another one fails. **No** is safer if a link keeps going up and down.

---

## Network I/O Control (NIOC)

Network I/O Control (NIOC) is a VDS-only feature that allocates bandwidth across different traffic types sharing the same physical uplinks. Without NIOC, a sudden burst of VM traffic could saturate an uplink and starve vSAN or vMotion traffic.

You can set three things for each type of traffic:

| Setting | What it does | When it applies |
|---|---|---|
| **Shares** (1–100) | Sets priority compared with other traffic | Only when the uplink is full |
| **Reservation** | Guarantees an amount of bandwidth | Always. All system reservations together can't be more than **75%** of the slowest uplink |
| **Limit** | Sets a maximum | Always, even when the uplink is idle |

NIOC controls traffic **leaving** the host. Source: [bandwidth for system traffic](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-networking/network-io-control/bandwidth-allocation-for-system-traffic.html).

### System Traffic Types

| Traffic Type | Default Shares | Notes |
|---|---|---|
| Virtual machine traffic | 100 | User VMs — typically the highest volume |
| vMotion | 50 | Live migration traffic |
| vSAN | 50 | Storage cluster traffic — critical for vSAN health |
| Management | 50 | Host management plane |
| iSCSI | 50 | Software iSCSI |
| NFS | 50 | NAS storage |
| vSphere Data Protection | 50 | Backup traffic |
| Fault Tolerance | 50 | FT logging — very latency-sensitive |
| vSphere Replication | 50 | Replication traffic |
| NVMe over TCP | 50 | In version 8. Storage traffic |

> **VCP-DCV Exam Note:** NIOC traffic types that appear on exams: **vMotion, vSAN, FT Logging, Management, and VM Traffic**. Know that NIOC is a **VDS-only** feature — VSS has no equivalent. **Shares** only matter when the uplink is full. A **reservation** is a guarantee. A **limit** always applies, so avoid limits on vSAN.

### Configuring NIOC

Select the VDS, open **Configure → Resource Allocation → System Traffic**, choose a traffic type and select **Edit**.

```powershell
# Read-only: is NIOC on, and what are the settings?
$cfg = (Get-VDSwitch "VDS-Production").ExtensionData.Config
$cfg | Select-Object Name, NetworkResourceManagementEnabled, NetworkResourceControlVersion
$cfg.InfrastructureTrafficResourceConfig |
  Select-Object Key,
    @{N='Shares';E={$_.AllocationInfo.Shares.Shares}},
    @{N='ReservationMbps';E={$_.AllocationInfo.Reservation}},
    @{N='LimitMbps';E={$_.AllocationInfo.Limit}}
```

A limit of `-1` means there's no limit. **Traffic shaping is a different feature.** `Get-VDTrafficShapingPolicy` doesn't show NIOC settings.

---

## Port Groups and VLANs

### VLAN Configuration Modes

| Mode | VLAN ID Setting | Behavior |
|---|---|---|
| **No VLAN (External)** | 0 | No VLAN tagging. The physical switch port must be an access port. |
| **VLAN** | 1–4094 | ESXi tags frames with the specified VLAN ID (802.1Q). Physical switch port must be a trunk. |
| **VLAN trunking (VGT)** | VSS: 4095. VDS: a list or range of VLANs | Guest OS handles VLAN tagging. Used for VMs that need direct VLAN control. Physical switch must be a trunk. |

### Private VLANs (PVLAN)

PVLANs allow layer-2 isolation within the same VLAN. Only available on VDS. Three port types:

| PVLAN Type | Can Communicate With |
|---|---|
| **Promiscuous** | All PVLAN ports (isolated and community). Used for gateway/firewall VMs. |
| **Isolated** | Promiscuous only. Cannot communicate with any other isolated or community port — maximum isolation. |
| **Community** | Other ports in the same community, plus promiscuous. Cannot reach isolated ports or other communities. |

**Use case:** A multi-tenant DMZ where VMs in the same VLAN must not reach each other. Promiscuous port = firewall VM. Isolated ports = individual tenant VMs. Community ports = a group of VMs that can talk to each other but not to other groups.

> **VCP-DCV Exam Note:** Know all three PVLAN types and their communication rules. **Isolated ports can only reach promiscuous ports** — they cannot reach each other even within the same PVLAN. Community ports can reach each other AND promiscuous. PVLAN requires VDS — VSS does not support it. The exam may present a scenario and ask which PVLAN type provides the required isolation.

---

## Multiple TCP/IP Stacks

By default, all VMkernel traffic shares a single TCP/IP stack with a single default gateway and routing table. Multiple TCP/IP stacks allow certain traffic types to use a **separate routing table and default gateway**.

| Stack | Traffic | Use Case |
|---|---|---|
| **Default** | Management, storage (iSCSI/NFS), FT logging | Standard host traffic |
| **vMotion** | vMotion only | Separate gateway for vMotion network |
| **Provisioning** | Cold migration, cloning, snapshots | Isolate provisioning traffic routing |
| **Custom** | User-defined | Advanced routing scenarios |

!!! warning "Using the vMotion stack turns off vMotion on the default stack"
    Once a host has a VMkernel adapter on the vMotion stack, **its adapters on the default stack stop being used for vMotion**. Set up every host in the cluster the same way, and test between two hosts first.

```bash
# See the stacks on this host
esxcli network ip netstack list

# If "vmotion" isn't listed, add it
esxcli network ip netstack add --netstack vmotion

# Create the adapter ON the vMotion stack. You can't move an existing one
esxcli network ip interface add --interface-name vmk2 \
  --portgroup-name "vMotion-PG" --netstack vmotion
esxcli network ip interface ipv4 set --interface-name vmk2 --type static \
  --ipv4 192.168.20.11 --netmask 255.255.255.0

# Give this stack its own default gateway
esxcli network ip route ipv4 add --netstack vmotion --network default --gateway 192.168.20.1

# Test it
vmkping -S vmotion -I vmk2 <the other host's vMotion IP address>
```

```text title="What to look for"
vmkping gets replies with no packet loss.
```

Source: [Broadcom KB 321012](https://knowledge.broadcom.com/external/article/321012/troubleshooting-vmotion-network-connecti.html).

**Why they exist:** Without separate stacks, vMotion and the management interface share the same routing table. If management is on 192.168.1.0/24 and vMotion is on 10.10.10.0/24, you need a route for both — but only one default gateway. Separate stacks eliminate this routing conflict by giving vMotion its own gateway.

---

## Network Topology Best Practices

| Recommendation | Rationale |
|---|---|
| Give vMotion its own VLAN and VMkernel adapter | Keeps it separate. On fast shared adapters, NIOC controls how much bandwidth it takes |
| Use jumbo frames (MTU 9000) only if every device supports them | They can lower CPU use, but **one wrong setting on the path breaks the connection** |
| Isolate management on its own VLAN | Prevents VM traffic from reaching host management plane |
| Use at least 2 uplinks per host | Provides redundancy — single NIC failure does not isolate the host |
| Use VDS for production clusters | Ensures consistent port group configuration across all hosts |
| Separate vMotion and storage VLANs | Prevents storage latency spikes during large vMotion events |
| Use link status for failure detection | Beacon probing only helps with 3 or more uplinks to separate switches |
| Enable NIOC on VDS | Prevents VM traffic bursts from starving vSAN or vMotion traffic |
| Use dedicated iSCSI NICs per path | Software iSCSI multipathing requires one vmk per physical NIC |

```bash
# Physical adapters: link state, speed and MTU
esxcli network nic list

# VMkernel adapters and their MTU
esxcli network ip interface list | grep -E "^vmk|MTU"

# Which adapters vSAN uses
esxcli vsan network list

# Test jumbo frames all the way to another host (-d means don't split packets)
vmkping -I vmk2 -d -s 8972 <the other host's IP address on that network>
```

```text title="What to look for"
Every adapter you need is Up at the right speed.
vmkping gets replies. If it only works without "-d -s 8972",
something on the path isn't set for jumbo frames.
```

---

## Related Pages

- [Cluster Services — DRS, HA, and vSAN](../cluster-services/)
- [vSphere Storage Concepts](../vsphere-storage/)
- [vSphere Lifecycle Management](../vsphere-lifecycle/)
- [ESXi Host Operations](../../products/esxi/)
