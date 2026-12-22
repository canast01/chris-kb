---
tags:
  - aws
  - architecture
  - vmware
description: "How Amazon EVS works: bare-metal hosts, the two deployment modes, VLAN subnets, NSX routing with VPC Route Server, and storage."
---
# Amazon EVS: How It Works

<div class="kb-summary">
EVS gives you ESX on whole EC2 servers inside your own VPC. VMware software runs on top as it does in your data center, but the network below belongs to AWS and follows AWS rules.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: down

seg: "NSX segment\n(your VMs)"
t1: "Tier-1 gateway"
t0: "Tier-0 gateway\non two Edge nodes"
rs: "VPC Route Server\n(two endpoints)"
rt: "VPC route tables"
tgw: "Transit gateway"

seg -> t1 -> t0
t0 -> rs: "BGP: here are\nmy VM networks"
rs -> rt: "writes routes"
rt -> tgw: "no automatic routes:\nadd static ones"
```

## Two ways to get VCF

| | EVS-deployed | Self-deployed |
|---|---|---|
| VCF version | 5.2.1, 5.2.2 | 9.0, 9.1 |
| Who installs VCF | EVS | You with the VCF Installer, or the tool EDO |
| Hosts at the start | Exactly 4 | You add them after the environment exists |
| Licence keys at the start | Needed | Not needed. VCF 9 starts in evaluation mode |
| NSX Edges and BGP | EVS sets them up | You set them up |
| Connection for status checks | SDDC Manager, made for you | VCF Operations. You create the connector |

After that, both modes are the same in one point: **you** patch and upgrade VCF.

## Hosts

A host is a whole EC2 server. Nobody else runs on it.

| Type | vCPU | Memory | Local disks | VCF |
|---|---|---|---|---|
| i4i.metal | 128 | 1,024 GiB | 30 TB | 5.2.x, 9.x |
| i7i.metal-24xl | 96 | 768 GiB | 22.5 TB | 5.2.x, 9.x |
| i7i.metal-48xl | 192 | 1,536 GiB | 45 TB | 5.2.2, 9.x |
| i7ie.metal-24xl | 96 | 768 GiB | 60 TB | 9.x |
| r7i.metal-24xl | 96 | 768 GiB | None | 9.x |
| r7i.metal-48xl | 192 | 1,536 GiB | None | 9.x |

All hosts in one cluster have to be the same type. The disk sizes are raw. What you can use is [much less](design-standards.md#how-much-space-is-left).

!!! danger "Never use the EC2 console for these hosts"
    The hosts are listed in EC2 like normal servers. If you stop, start or terminate one there, **the vSAN data on its local disks is lost**. Use the EVS console, the EVS commands, or the vSphere Client.

## Storage

- **Hosts with local disks** use vSAN ESA. The older vSAN type, OSA, isn't supported.
- **Hosts without disks (r7i)** use external storage, such as Amazon FSx for NetApp ONTAP or FSx for OpenZFS.
- ESX itself starts from a small EBS volume.

Local disks live only as long as the server. That's why a host has to be replaced **before** AWS takes its hardware out of service.

## Networks

EVS creates **10 VLAN subnets** in your VPC. You choose the address ranges once. They can't be changed or added later.

| VLAN subnet | What it carries |
|---|---|
| `vmkManagement` | Management of the ESX hosts |
| `vmManagement` | vCenter, SDDC Manager, NSX Manager |
| `vMotion` | Moving running VMs |
| `vSan` | Storage traffic between hosts |
| `vTep`, `edgeVTep` | NSX tunnels of hosts and Edge nodes |
| `nsxUplink` | Tier-0 to VPC Route Server |
| `hcx` | HCX |
| `expansionVlan1`, `expansionVlan2` | Spare, for example for NSX Federation |

Your own VMs **don't** go into these subnets. They go onto NSX segments.

Three things surprise VMware people:

1. **Security groups don't work here.** Only network ACLs filter traffic in the VLAN subnets.
2. **Route tables matter.** After creation you have to link the VLAN subnets to a route table yourself. Without that, NSX has no connection.
3. **The transit gateway doesn't learn NSX routes.** You add each VM network by hand.

## Routing with VPC Route Server

VPC Route Server speaks BGP with the Tier-0 gateway. It writes the VM networks into the VPC route tables. If the active Edge node fails, the other one takes over and the routes change.

- One Tier-0 gateway per environment, on two Edge nodes in Active/Standby mode.
- Two Route Server endpoints, both in the service access subnet.
- No BFD, only the normal BGP keepalive. A failover isn't instant, so test how your applications react.

## Who does what

| Task | AWS | You |
|---|---|---|
| Server hardware and firmware | Yes | |
| Tell you about planned maintenance | Yes | Replace the host in time |
| First VCF installation | Only 5.2.x | 9.x |
| Patches and upgrades of VCF | | Yes |
| Watch the hosts, vSAN and NSX | | Yes |
| Backup | | Yes |
| Routes, network ACLs, DNS | | Yes |

## Sources

- [Supported VCF versions and instance types](https://docs.aws.amazon.com/evs/latest/userguide/versions-provided.html)
- [NSX Edge and Route Server design](https://docs.aws.amazon.com/evs/latest/userguide/plan-nsx-design.html)
- [Supported network configurations](https://docs.aws.amazon.com/evs/latest/userguide/plan-network-supported.html)
- [VCF feature support](https://docs.aws.amazon.com/evs/latest/userguide/vcf-feature-support.html)

## See also

- [Design](design-standards.md)
- [Ports](ports.md)
