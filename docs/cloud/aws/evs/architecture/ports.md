---
tags:
  - aws-evs
  - aws
  - vmware
  - networking
  - firewall
  - ports
description: "Firewall port reference for AWS Elastic VMware Service (EVS). EVS runs VMware vSphere, vSAN, and NSX-T natively on AWS bare-metal infrastructure inside..."
---
# AWS Elastic VMware Service (EVS) — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for AWS Elastic VMware Service (EVS). EVS runs VMware vSphere, vSAN, and NSX-T natively on AWS bare-metal infrastructure inside customer VPCs. Port requirements are identical to a standard VMware SDDC — traffic flows within the VPC using the same protocols as on-premises VMware.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>
![AWS Elastic VMware Service (EVS) — Ports and Network Requirements](../../../../assets/cloud-aws-evs-architecture-ports.svg)

## Before you begin

- EVS hosts run inside the customer's **VPC** — all inter-host traffic (vSAN, vMotion, NSX Geneve) is VPC-internal and not subject to AWS internet firewalls.
- AWS **security groups don't apply** to traffic on the ENIs in EVS VLAN subnets; control it with **network ACLs** (stateless — allow the return traffic too), which must allow the same ports as a standard vSphere deployment plus the traffic EVS requires ([Create a network ACL for VLAN subnet traffic](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-nacl-cong.html)).
- External access to vCenter and NSX Manager goes through the **VPC** (no internet exposure required — use Direct Connect or Site-to-Site VPN attached to a transit gateway; EVS requires the transit gateway for on-premises connectivity).
- EC2 instances in the same VPC can access EVS datastores via iSCSI or NFS through the VPC fabric.

## Management Access (VPN/Direct Connect → EVS VPC)

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 443 | TCP | Admin workstations (via DX/VPN) | vCenter Server | vSphere web client and API |
| 443 | TCP | Admin workstations (via DX/VPN) | NSX Manager | NSX-T web UI and API |
| 22 | TCP | Jump hosts | ESXi management IP | ESXi SSH (diagnostics) |
| 5480 | TCP | Admin workstations | vCenter VCSA | VCSA appliance management UI |

## ESXi Host Ports (VPC-Internal)

| Port | Protocol | Traffic | Purpose |
|---|---|---|---|
| 902 | TCP | vCenter → ESXi | ESXi authd agent |
| 8000 | TCP | ESXi ↔ ESXi | vMotion migration traffic |
| 6081 | UDP | ESXi ↔ ESXi | NSX Geneve overlay (TEP traffic) |
| 12345, 12346 | UDP | ESXi ↔ ESXi | vSAN CMMDS cluster membership |
| 2233 | TCP | ESXi ↔ ESXi | vSAN RDT data traffic |
| 3260 | TCP | ESXi ↔ storage | iSCSI (if additional iSCSI storage used) |
| 2049 | TCP | ESXi ↔ storage | NFS (if NFS datastores used) |

## NSX-T (VPC-Internal)

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 443 | TCP | ESXi transport nodes | NSX Manager | MPA — management plane agent connection |
| 5671 | TCP | ESXi transport nodes | NSX Manager | RabbitMQ — NSX messaging bus |
| 6081 | UDP | Transport node ↔ Transport node | Geneve overlay traffic (inter-VM east-west) |
| 179 | TCP | NSX edge nodes | Upstream BGP peer | BGP peering for north-south routing |

## AWS EVS API (Outbound — Control Plane)

| Port | Protocol | Source | Destination | Purpose |
|---|---|---|---|---|
| 443 | TCP | Amazon EVS (service access subnet) | Host management VLAN and management VLAN subnets | HTTPS access that EVS requires |
| 22 | TCP | Amazon EVS (service access subnet) | Host management VLAN and management VLAN subnets | SSH access that EVS requires |
| 53 | TCP/UDP | Amazon EVS | DNS servers in the DHCP option set | DNS queries from EVS |
| 179 | TCP | NSX Edge uplink IPs | VPC Route Server endpoints | BGP with Amazon VPC Route Server |

Source: [Create a network ACL for VLAN subnet traffic](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-nacl-cong.html) (required traffic table, checked 2026-11-26). vSphere Fault Tolerance is not supported on EVS ([VCF feature support](https://docs.aws.amazon.com/evs/latest/userguide/vcf-feature-support.html)).

## Firewall Zone Summary

| From | To | Ports | Notes |
|---|---|---|---|
| Admin (via DX/VPN) | vCenter / NSX Manager | 443, 5480 | Management access — must traverse VPN or Direct Connect |
| vCenter | ESXi hosts | 443, 902 | vSphere management |
| ESXi ↔ ESXi (VPC-internal) | ESXi ↔ ESXi | 8000, 2233, 6081, 12345-12346 | vMotion, vSAN, NSX — network ACL on the VLAN subnets (security groups don't apply) |
| Transport nodes | NSX Manager | 443, 5671 | NSX fabric control |
| Amazon EVS | Host management + management VLAN subnets | 443, 22 | EVS control-plane access (required) |

## Verify

```bash
# These reachability checks use the system's trusted CAs. For a server with an internal CA, add --cacert <ca-file>. Never skip the check with -k
# From admin workstation (via DX/VPN) — test vCenter
curl -s -o /dev/null -w "%{http_code}" https://<vcenter-ip>/

# From admin workstation — test NSX Manager
curl -s -o /dev/null -w "%{http_code}" https://<nsx-manager-ip>/

# From ESXi host (VPC-internal) — test vSAN port to peer
nc -zv <peer-esxi-ip> 2233

# Verify the network ACL on the EVS VLAN subnets allows vSAN ports
# (security groups don't apply to VLAN-subnet ENIs)
aws ec2 describe-network-acls --filters Name=association.subnet-id,Values=<vlan-subnet-id>
```


```text title="Expected output"
200
200
Connection to 10.42.18.15 port 2233 [tcp/*] succeeded!
(describe-network-acls output varies; see https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-network-acls.html)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `Connection to <peer-esxi-ip> port 2233 [tcp/*] failed!` | Verify the peer ESXi host IP is correct, the network ACL on the vSan VLAN subnet allows port 2233 in both directions (NACLs are stateless), and the host is running. |
## See also

- [AWS EVS — Architecture](../how-it-works/)
- [AWS — Ports](../architecture/ports.md)
- [VMware vSphere — Ports](../../../../virtualization/vmware/products/vcenter/architecture/ports.md)
- [VMware vSAN — Ports](../../../../virtualization/vmware/products/vsan/architecture/ports.md)
- [VMware NSX — Ports](../../../../virtualization/vmware/products/nsx/architecture/ports.md)
