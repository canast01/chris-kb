---
tags:
  - internals
  - nsx
  - nsx-4
  - vmware
description: "How NSX moves traffic on ESXi hosts: the vSphere Distributed Switch, tunnel endpoints, Geneve, distributed routing, the distributed firewall and Edge nodes."
---
# NSX Data Plane

<div class="kb-summary">
On each ESXi host, NSX adds distributed routing and a distributed firewall to the vSphere Distributed Switch (VDS). Hosts send overlay traffic to each other through Geneve tunnels between tunnel endpoints (TEPs). Edge nodes handle traffic to and from the physical network.

*Applies to: NSX 4.x with vSphere 7.x / 8.x*
</div>

```d2
direction: down

a: "VM-A on host 1" {shape: rectangle}
v1: "Host 1 virtual switch\nfirewall and routing" {shape: rectangle}
t1: "Host 1 TEP" {shape: rectangle}
ph: "Physical network\nMTU 1600 or more" {shape: rectangle}
t2: "Host 2 TEP" {shape: rectangle}
v2: "Host 2 virtual switch\nfirewall and routing" {shape: rectangle}
b: "VM-B on host 2" {shape: rectangle}

a -> v1
v1 -> t1
t1 -> ph: "Geneve, UDP 6081"
ph -> t2: "Geneve, UDP 6081"
t2 -> v2
v2 -> b
```

## Host Switch: VDS, Not N-VDS

On ESXi hosts, NSX 4.x runs on a **vSphere Distributed Switch, version 7.0 or later**. The older NSX switch, N-VDS, is no longer supported there.

| NSX version | Switch on ESXi hosts |
|-------------|----------------------|
| Before NSX-T 3.0 | N-VDS |
| NSX-T 3.x | VDS 7.0 or later (recommended for new deployments), or N-VDS |
| NSX 4.0.0.1 and later | VDS only |

- NSX **Edge nodes** and bare metal workloads still use N-VDS.
- NSX 4.0 also dropped support for KVM hosts.
- **Before you upgrade from NSX-T 3.x to 4.x, move ESXi hosts from N-VDS to VDS.** The upgrade pre-check warns about hosts that still use N-VDS.

Uplink profiles in NSX Manager still set the teaming policy, the active and standby uplinks, and the VLAN for the TEPs.

Sources: [NSX 4.0.0.1 release notes](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-0/release-notes/vmware-nsx-4001-release-notes.html) and [Broadcom KB 410467](https://knowledge.broadcom.com/external/article/410467/hosts-configured-with-nvds-switches-warn.html).

## TEP: Tunnel Endpoint

Each transport node (ESXi host or Edge node) has one or more TEP IP addresses used as tunnel source/destination.

**TEP requirements:**

| Requirement | Value |
|-------------|-------|
| TEP VLAN | Dedicated VLAN; separate from management and VM VLANs |
| IP addressing | Static, IP pool or DHCP |
| MTU | At least 1600 bytes on the whole path; 1700 recommended, or 9000 if the network supports it |
| Routing | TEPs must be L3-routable to each other (same subnet or routed across racks) |
| BFD | Enabled by default between TEP pairs for sub-second failure detection |

TEP IP is assigned to the VMkernel adapter created during host transport node preparation. Multiple TEPs per host (multi-TEP) are supported for uplink redundancy; each uplink can have its own TEP IP.

## Geneve Encapsulation

NSX uses Geneve (Generic Network Virtualization Encapsulation, [RFC 8926](https://www.rfc-editor.org/rfc/rfc8926)) for overlay tunnels. It wraps the VM's whole Ethernet frame in a UDP packet.

**What Geneve adds to a 1500-byte VM packet (IPv4):**

| Part | Size |
|------|------|
| VM's own Ethernet header, now carried inside the tunnel | 14 bytes |
| Geneve header without options | 8 bytes |
| Geneve options | Varies |
| UDP header | 8 bytes |
| Outer IP header | 20 bytes |
| **Total without options** | **50 bytes** |

The packet on the physical network is therefore at least 1550 bytes, and **larger when NSX adds options**. That's why there's no single overhead figure, and why VMware asks for spare room:

- **Minimum MTU:** 1600 bytes
- **Recommended:** 1700 bytes, or 9000 where the physical network supports it

Set the same value along the whole path. Source: [Guidance to Set Maximum Transmission Unit](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-0/mtu-guidance.html).

**Geneve VNI (Virtual Network Identifier):**

- A 24-bit field, so about 16 million values are possible.
- It tells the receiving host which NSX segment the frame belongs to.

## BFD: Bidirectional Forwarding Detection

BFD sends small packets between tunnel endpoints to find out quickly when a path has failed.

| Where | Interval | Missed packets | Time to detect |
|-------|----------|----------------|----------------|
| Edge VM (minimum) | 500 ms | 3 | 1.5 seconds |
| Bare metal Edge (minimum) | 50 ms | 3 | 150 ms |
| Tunnels between transport nodes (default) | 1 second | 3 | About 3 seconds |

An ESXi host only forms tunnels when a powered-on VM on it is connected to an NSX segment. A host with no such VMs showing no tunnels isn't a fault by itself.

Sources: [NSX Reference Design Guide](https://nsx.techzone.vmware.com/resource/nsx-reference-design-guide) and the [NSX 4.1 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/nsx/nsx/vmware-nsx-4-1.pdf).

## Distributed Router (DR)

The Distributed Router runs in the kernel of every ESXi transport node. It's the first hop (default gateway) for VMs on NSX segments.

**Routing happens on the host where the traffic starts:**

1. VM-A on host 1 sends a packet to VM-B on host 2, in another segment.
2. The DR on **host 1** routes it into VM-B's segment.
3. Host 1 sends it through the Geneve tunnel, and host 2 delivers it to VM-B.
4. The reply is routed by the DR on **host 2**.

If both VMs are on the same host, the packet never leaves it. No Edge node is involved in either case, unless the traffic needs a service that runs on an Edge, such as NAT.

Source: [NSX Reference Design Guide](https://nsx.techzone.vmware.com/resource/nsx-reference-design-guide).

## Edge Nodes: N-S Traffic

Edge nodes handle traffic that must leave the NSX overlay — northbound to physical network, internet, or external services.

| Edge function | Description |
|---------------|-------------|
| BGP/OSPF peering | Edge Tier-0 gateway peers with physical routers; redistributes NSX routes |
| NAT | Source NAT (SNAT) for VM outbound; destination NAT (DNAT) for inbound |
| Load Balancer | Layer 4 (TCP/UDP) and Layer 7 (HTTP/HTTPS) load balancing |
| VPN | IPsec site-to-site; L2 VPN for extending segments to remote sites |
| Tier-0 SR (Service Router) | Centralized services run on Edge; N-S traffic always hairpins through Edge |

Edge nodes are deployed as VMs or bare-metal appliances and configured as **Edge Transport Nodes** in NSX. Multiple Edges form an **Edge Cluster** for redundancy; Tier-0 active-active or active-standby failover across Edge cluster members.

## DFW: Distributed Firewall

The Distributed Firewall is a stateful, kernel-level per-vNIC firewall implemented in fast path.

| Characteristic | Value |
|----------------|-------|
| Enforcement point | Every VM network adapter (vNIC): when traffic leaves the source VM and again when it enters the destination VM |
| State | Stateful connection tracking (TCP, UDP, ICMP); connection table maintained per host |
| Scale | Look up your version in [VMware Configuration Maximums](https://configmax.broadcom.com/) |
| Rule categories | Ethernet, Emergency, Infrastructure, Environment, Application (processed in order) |
| Grouping | Workloads are put in groups by tag, VM name, segment or IP address |
| Fast path | Kernel data-path module; no context switch to user space for rule evaluation |

**DFW rule processing order:**
Rules are evaluated top-to-bottom within each category. Category order (highest to lowest priority):
1. Ethernet (Layer 2)
2. Emergency (high-priority block rules)
3. Infrastructure (management traffic allow)
4. Environment (zone-to-zone rules)
5. Application (micro-segmentation rules)
6. Default (default allow or deny at bottom)

## NSX Component Reference

| Component | Layer | Per-host or centralized | Failure domain |
|-----------|-------|------------------------|----------------|
| VDS with NSX | Data plane (L2) | Per-host | Host — a failure affects that host only |
| TEP | Tunnel endpoint (L3) | Per-host | Host — TEP loss isolates that host's overlay traffic |
| Distributed Router (DR) | Data plane (L3) | Per-host | Host — E-W routing for VMs on that host |
| Distributed Firewall (DFW) | Data plane (L4–L7) | Per-host (per-vNIC) | vNIC — DFW failure isolated to individual VM connection |
| NSX Manager | Control + management plane | 3-node cluster | Manager node — cluster tolerates one node failure |
| Edge Transport Node | Service plane (NAT/BGP/LB/VPN) | Per-Edge VM/BM | Edge node — Edge cluster provides failover |
| Tier-0 SR | Service Router | Per-Edge node | Edge node — active-standby or active-active per cluster |
| Tier-1 DR | Distributed Router (Tier-1) | Per-host | Host — instantiated per host with connected VMs |
