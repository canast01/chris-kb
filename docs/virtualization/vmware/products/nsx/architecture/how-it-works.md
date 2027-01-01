---
tags:
  - architecture
  - nsx
  - nsx-4
  - vmware
description: "How NSX works: managers and hosts, Geneve tunnels, Tier-0 and Tier-1 gateways, and the way of a packet from a VM to the outside."
---
# NSX — How It Works

<div class="kb-summary">
How NSX works: managers and hosts, Geneve tunnels, Tier-0 and Tier-1 gateways, and the way of a packet from a VM to the outside.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

NSX makes networks, routers and firewalls in software, inside your ESXi hosts:

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
m: "3 NSX Managers: store your\nsettings and work out the rules"
h: "ESXi hosts: switch,\nroute and filter"
e: "Edge nodes: way out,\nNAT and VPN"
r: "Your physical routers"
m -> h
m -> e
h <-> e: "Geneve tunnels,\n6081 UDP"
e -> r: "BGP"
```

**If the Managers are down, traffic keeps flowing.** You only can't change anything.

| Part | What it does |
|---|---|
| NSX Manager | 3 VMs. You work here. The *controller* is a service inside them, not extra VMs |
| Host (*transport node*) | Runs the networks, the routing between them and the firewall |
| Edge node | VM or physical server for traffic to the outside, NAT, VPN and DHCP |

## Networks and Tunnels

A **segment** is a network for VMs. VMs in the same segment talk directly, even on different hosts:

| Segment | How it travels | Use it for |
|---|---|---|
| Overlay | In a Geneve tunnel between the hosts. The physical switches don't see it | VMs |
| VLAN | As a normal VLAN | Links from the Edge nodes to the routers |

A **transport zone** says which hosts and Edge nodes can use a segment. If a host isn't in the zone, its VMs can't use the network.

**The tunnels need bigger packets (MTU).** Small pings then work, but large transfers hang:

| MTU on the physical network | |
|---|---|
| 1600 | The minimum |
| 1700 | The least that Broadcom advises |
| **9000** | Best, if **every** switch and router on the way has it |

Source: [MTU guidance](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/installation-guide/transport-zones-and-transport-nodes/mtu-guidance.html). Check the tunnels on an Edge node:

```bash
get bfd-sessions
```

Every session should say that it's up. If not, see [Tunnels and Connectivity](../../../topics/scenarios/nsx-connectivity-broken.md).

## Routers: Tier-0 and Tier-1

| | Tier-1 | Tier-0 |
|---|---|---|
| Connects | The segments of one team or app | All Tier-1 gateways with your physical routers |
| Runs on | Every host. With NAT or other services, also on Edge nodes | Hosts and Edge nodes |
| Talks to routers with | Nothing. It only knows its Tier-0 | BGP, OSPF or fixed routes |

**Only give a Tier-1 an Edge cluster if it needs services.** Without one, traffic between its networks never leaves the hosts. With one, traffic to the outside always takes a detour through that Edge node, even if you use no service ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/advanced-network-management/tier-1-gateways/add-an-nsx-tier-1-gateway.html)).

| Tier-0 mode | How it works | Choose it when |
|---|---|---|
| Active-active, the default | All Edge nodes send traffic | You want speed, and do NAT on Tier-1 |
| Active-standby | One works, one waits | You need VPN on Tier-0 |
| Active-active, *stateful* | All work, also with NAT and firewall. No VPN | Large setups. **You can't change it later** |

Source: [Tier-0 gateway](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/advanced-network-management/tier-0-gateways/add-an-nsx-tier-0-gateway.html) and [stateful services](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/advanced-network-management/tier-0-gateways/stateful-services-on-tier-0-and-tier-1-gateways.html).

## The Way of a Packet to the Outside

1. The VM sends a packet. The firewall checks it **at the VM's network card**.
2. The Tier-1 on the same host routes it.
3. The Tier-0 on the same host picks an Edge node, and sends the packet there in a tunnel.
4. The Edge node checks it with the gateway firewall, if that's on, and sends it to your physical router.

If a Tier-1 has an Edge cluster, the packet visits that Edge node between steps 2 and 3.

## Sizes of the Edge Nodes

| Size | CPUs | Memory | Disk | Good for |
|---|---|---|---|---|
| Small | 2 | 4 GB | 200 GB | Only tests |
| Medium | 4 | 8 GB | 200 GB | Less than 2 Gbps |
| Large | 8 | 32 GB | 200 GB | 2 to 10 Gbps |
| Extra Large | 16 | 64 GB | 200 GB | More than that, VPN, TLS inspection, attack detection |
| Physical server | 8 cores or more | 64 GB or more in 9.1 | 200 GB | The most traffic |

Sources: [Edge VM](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/advanced-network-management/administration-guide/installing-nsx-edge/edge-vm-system-requirements.html) and [physical Edge](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/advanced-network-management/installing-nsx-edge/edge-bare-metal-requirements.html). The speeds are Broadcom's advice for planning, not a promise.

**Use at least two Edge nodes, on different hosts.** Before one goes into maintenance, check with your network team that the others can carry its traffic. Do one at a time.

## Firewall

The **distributed firewall** works at the network card of every VM. So it can also block two VMs on the same host. It reads the groups of rules in this order:

1. **Ethernet:** by MAC address
2. **Emergency:** block something at once
3. **Infrastructure:** DNS, time, backup, monitoring
4. **Environment:** for example test and production
5. **Application:** the rules of each app

The first rule that fits wins. **Don't guess what the last, built-in rule does.** Look at it, and plan and test before you change it. A block there can stop everything.

## DHCP

The DHCP server of NSX runs **on the Edge nodes**, not on the hosts. So you need an Edge cluster for it ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/networking-settings/add-an-nsx-dhcp-profile/add-an-nsx-dhcp-server-profile.html)). NSX can also pass the requests on to your own DHCP server (*relay*).

## VPN

NSX makes IPsec tunnels to other sites, and L2 VPN to stretch a network. Both run on Edge nodes. Use IKEv2, AES-256, SHA-256 or better and DH group 14 or higher, **the same on both sides**. See the state on the Edge node:

```bash
get ipsecvpn session summary
```

## Old Versions

**NSX-V** (version 6.x) is a different, older product. It gets no more security fixes. **NSX-T** is the old name of today's NSX. Since 4.0 it works only with ESXi, no longer with KVM ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-0/release-notes/vmware-nsx-4001-release-notes.html)).

## Logs and Ports

On an NSX Manager:

| Log | Look here for |
|---|---|
| `/var/log/syslog` | Everything |
| `/var/log/policy/policy.log` | What you set in the browser |
| `/var/log/proton/nsxapi.log` | The manager itself |
| `/var/log/cloudnet/nsx-ccp.log` | The controller |
| `/var/log/nsx-audit.log` | Who changed what |

On an Edge node, type `get log-file syslog follow`. Source: [log files](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/operations-and-management/understanding-support-bundle-file-paths.html). All ports are on the [Ports](ports.md) page.

## See also

- [Design Standards](design-standards.md)
- [Deploy](../deploy/index.md)
- [CLI Reference](../operations/cli-reference.md)
- [NSX Data Plane](../../../internals/nsx-data-plane/index.md)
