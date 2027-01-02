---
tags:
  - networking
description: "Plan a data center network in simple steps: two of everything, zones and firewalls, VLANs, jumbo frames, and private lines to AWS and Azure."
---
# Network Design

<div class="kb-summary">
Plan a network for a data center: two of everything, separate zones, and the right packet size.

*Applies to: any vendor. Cloud speeds checked in January 2027*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
i: "Internet, WAN"
f: "Two firewalls"
c: "Two core or\nspine switches"
a: "Two switches\nin each rack"
h: "Each server:\none cable to each"
i -> f -> c -> a -> h
```
## The Short Version

1. **Two of everything**, and test it: switch one off, and see if all still works
2. **Zones** with a firewall between them. Start with *deny all*
3. Management is never reachable from the internet
4. Storage has its own VLANs
5. Same packet size (MTU) on the **whole** way

## Which Shape?

| Shape | Good for |
|---|---|
| **Two layers:** core and access | small sites |
| **Three layers:** core, distribution, access | campus, older data centers |
| **Spine and leaf:** each rack switch connects to each spine | new data centers, much traffic between servers |

With spine and leaf, each server is the same distance from every other one. You grow by adding a switch.

## Zones

| Zone | What's in it | Who may come in |
|---|---|---|
| Internet | everybody else | |
| DMZ | websites, reverse proxy | internet, only the published ports |
| Production | applications, databases | DMZ and users, only needed ports |
| Management | vCenter, hosts, switches | admins, through a VPN or jump server |
| Storage | arrays | only the servers that need them |
| Backup | backup servers | nobody, if possible. **They fetch the data themselves** |

Protect backup the most. An attacker who has production **must not** reach it.

## VLANs

- One purpose per VLAN, with an owner and a list of addresses
- Carry only the VLANs that are needed on each trunk
- Don't use VLAN 1 for your data
- iSCSI: two VLANs, one for each path

## Load Balancers

- For visitors from outside: in the DMZ. For traffic inside: in production
- Always a **pair**
- The health check should test the application, not only the port
- If users must stay on one server, use a cookie. Many users can share one address

## Jumbo Frames

A normal packet carries 1,500 bytes, a jumbo frame about 9,000. That saves work for the CPU. It's **not required** for storage or vMotion. Broadcom leaves the [choice for vSAN](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-network-design/ip-network-transport-configuration/jumbo-frames.html) to you, and recommends them for new VCF 9 networks.

!!! warning "All or nothing"
    One device with a smaller size is enough to cause trouble: small tests work, and **large copies hang**. Set the switches first, and the servers last.

| Traffic | Size |
|---|---|
| Management, normal VMs | 1,500 |
| vMotion, vSAN, iSCSI, NFS | 1,500, or 9,000 on the whole way |
| NSX between hosts (overlay) | at least 1,600 |
| Lines to other sites and the cloud | ask the provider, and test |

On switches, set the highest value that the vendor offers, often 9,216. Then test from a host. The `-d` forbids splitting:

```bash
vmkping -I <vmk> -d -s 8972 <other-host>
```

8,972 bytes plus 28 bytes of headers are 9,000. Linux and Windows: [Test jumbo frames](../protocols/iscsi/troubleshooting/index.md#test-jumbo-frames).

## Private Lines to the Cloud

| Line | Speed |
|---|---|
| AWS Direct Connect, your own port | 1, 10, 100 or 400 Gbps |
| AWS Direct Connect, through a partner | 50 Mbps to 25 Gbps |
| Azure ExpressRoute, through a partner | 50 Mbps to 10 Gbps |
| Azure ExpressRoute Direct | 10, 100 or 400 Gbps (400 only in some places) |

- **One line isn't enough.** Take two, in two buildings, or a VPN as a second way. Test the switch
- The line is private, but that **doesn't mean encrypted**. Ask for MACsec, or use a VPN on top
- **AWS:** partner lines drop what goes over the limit. Jumbo frames are possible
- **Azure:** don't plan with jumbo frames on ExpressRoute
- Only announce the networks that the cloud needs. A default route sends **all** its internet traffic through you
- **Azure Premium** reaches other parts of the world. *Global Reach* is something else: it connects your own sites with each other

## Before You Go Live

- [ ] Switch off each switch, firewall and line, one at a time. All still works
- [ ] Each server is connected to two switches
- [ ] Nothing is allowed with *any to any*
- [ ] From a normal PC, you **can't** reach the management network
- [ ] The packet size test works between all hosts
- [ ] Alerts arrive when a line is down or a port has errors
- [ ] The drawing and the address list are right, and you can read them **when the network is down**

## Sources

- AWS: [Direct Connect speeds](https://docs.aws.amazon.com/directconnect/latest/UserGuide/connection_options.html)
- Microsoft: [ExpressRoute Direct](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-erdirect-about), [ExpressRoute FAQ](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-faqs)

## See also

- [Switching and Routing](../switching-routing/index.md)
- [iSCSI troubleshooting](../protocols/iscsi/troubleshooting/index.md)
- [Networking](../index.md)
