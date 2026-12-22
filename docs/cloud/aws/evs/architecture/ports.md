---
tags:
  - aws
  - architecture
  - vmware
  - networking
  - ports
description: "Ports for Amazon EVS: what the service needs, what VMware needs between the hosts, and how to write network ACLs for the VLAN subnets."
---
# Amazon EVS: Ports

<div class="kb-summary">
Network ACLs are the only AWS filter for the VLAN subnets. They have no memory, so you have to allow the way back too.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

evs: "EVS service\n(service access subnet)"
adm: "Your administrators"
mgmt: "vCenter, NSX,\nSDDC Manager"
esx: "ESX hosts"
t0: "NSX Edge nodes"
rs: "Route Server"
dns: "DNS servers"

evs -> mgmt: "443, 22"
evs -> esx: "443, 22"
evs -> dns: "53"
adm -> mgmt: "443, 5480"
mgmt -> esx: "443, 902"
t0 -> rs: "179"
```

## Before you begin

- **Security groups have no effect** in the VLAN subnets.
- They do work for the service access subnet, for example for Route Server and FSx.
- If the ports of the first table are blocked, creating the environment **fails**.

## What EVS needs

| From | To | Port | Why |
|---|---|---|---|
| EVS | DNS servers | 53 TCP and UDP | Names |
| EVS | `vmkManagement`, `vmManagement` | 443 TCP | Control |
| EVS | `vmkManagement`, `vmManagement` | 22 TCP | Control |
| NSX Edge uplinks | Route Server endpoints | 179 TCP | Routes (BGP) |

For VCF 9.x you also need, for the installation:

| From | To | Port |
|---|---|---|
| `vmManagement` | Internet through the NAT gateway | 443 TCP |
| `vmkManagement`, `vmManagement` | DNS servers | 53 TCP and UDP |
| Your jump server | `vmkManagement`, `vmManagement` | 443 TCP |

## What VMware needs

| Traffic | Port |
|---|---|
| Administrator to vCenter, NSX Manager, SDDC Manager | 443 TCP |
| Administrator to the vCenter appliance page | 5480 TCP |
| vCenter to hosts | 443 TCP, 902 TCP and UDP |
| vMotion | 8000 TCP |
| vSAN data | 2233 TCP |
| vSAN cluster | 12321 UDP |
| vSphere HA | 8182 TCP and UDP |
| NSX tunnels | 6081 UDP |
| Hosts and Edge nodes to NSX Manager | 443, 1234, 1235 TCP |

This is a short list. Broadcom's [ports tool](https://ports.broadcom.com/) has the complete one for your version, including HCX.

## Storage

| Storage | Port |
|---|---|
| FSx for OpenZFS, NFS | 111, 2049, 20001–20003 TCP and UDP |
| FSx for NetApp ONTAP, NFS | 111, 635, 2049, 4045, 4046 TCP and UDP, 4049 UDP |
| FSx for NetApp ONTAP, iSCSI | 3260 TCP |

These go between the `vmkManagement` subnet and the subnet of the storage.

## Network ACL that's safe to start with

Inside the EVS VPC, allow everything first. Then restrict what comes from **outside**. A missing vSAN port between the hosts can stop your whole storage, so be careful with small rules there.

| Rule | Direction | Source or target | Port | Action |
|---|---|---|---|---|
| 100 | In and out | VPC range | All | Allow |
| 110 | In | Network of the administrators | 443, 5480 TCP | Allow |
| 110 | Out | Network of the administrators | 1024–65535 TCP | Allow |
| 120 | Out | Internet | 443 TCP | Allow |
| 120 | In | Internet | 1024–65535 TCP | Allow |

Rules for DNS, time, backup and monitoring outside the VPC come on top. NSX filters the traffic of your VMs, see [Hardening](../security/hardening.md).

Use a **separate** ACL for the `hcx` subnet if HCX runs over the internet.

## Verify

```bash
# Which ACL does a VLAN subnet use, and what does it allow?
aws ec2 describe-network-acls --filters Name=association.subnet-id,Values=<subnet-id> \
  --query 'NetworkAcls[0].Entries[].[RuleNumber,Egress,Protocol,CidrBlock,RuleAction,PortRange.From,PortRange.To]' --output table
```

```bash
# From your jump server: is the port open?
nc -zv <vcenter-name> 443

# On an ESX host: can it reach another host in the vSAN network?
vmkping -I <vmk-of-vsan> <vsan-ip-of-the-other-host>
```

Protocol `6` is TCP, `17` is UDP, `-1` is everything.

## Sources

- [Create a network ACL for VLAN subnet traffic](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-nacl-cong.html)
- [Broadcom ports tool](https://ports.broadcom.com/)

## See also

- [AWS ports](../../architecture/ports.md)
- [vCenter ports](../../../../virtualization/vmware/products/vcenter/architecture/ports.md)
- [vSAN ports](../../../../virtualization/vmware/products/vsan/architecture/ports.md)
- [NSX ports](../../../../virtualization/vmware/products/nsx/architecture/ports.md)
