---
tags:
  - azure
  - certifications
description: "Azure certification weak areas: NSG and ASG, peering and VPN, roles and policy, storage copies, disk types and load balancers."
---
# Azure Certification Weak Areas

<div class="kb-summary">
Pairs that look the same in a question, and how to tell them apart.

*Applies to: Azure certifications, checked on 2026-12-31*
</div>

## NSG or ASG

- A **network security group (NSG)** holds the rules. You attach it to a subnet or a network card.
- An **application security group (ASG)** is a name for a group of VMs. You use it **inside** an NSG rule.

*"Rules must not change when a VM gets a new address"* means ASG.

## Peering or VPN

| | VNet peering | VPN gateway |
|---|---|---|
| Path | Microsoft network | Encrypted tunnel |
| Connects to your own building | No | Yes |
| Speed limit | Only that of the VM | That of the gateway, at most 10 Gbps |
| You pay for | Traffic | Every hour, and traffic |

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "VNet A"
h: "Hub VNet\nwith a firewall"
b: "VNet B"
a -> h: "peering"
h -> b: "peering"
a -> b: "blocked without\na route via the hub" {style.stroke-dash: 5}
```

**Peering doesn't pass traffic on.** A sees the hub and the hub sees B, but A doesn't see B. Use a firewall in the hub with route tables, or Virtual WAN.

For new VPN gateways take a size with **AZ** in the name, such as `VpnGw2AZ`.

## Roles or policy

- **Roles:** *who* may do something.
- **Policy:** *what* may exist, no matter who creates it.

An owner can still be stopped by a policy.

## Copies of your storage

| Type | Copies | Where | Survives |
|---|---|---|---|
| LRS | 3 | One data centre | A broken disk or server |
| ZRS | 3 | Three zones | A lost zone |
| GRS | 6 | Two regions | A lost region |
| GZRS | 6 | Three zones and a second region | A lost zone or region |

**Reading from the second region** at any time needs RA-GRS or RA-GZRS. Copies to the second region arrive later, so the newest data can be missing.

## Disks

| Disk | Max IOPS | Max MB/s | Can start a VM |
|---|---|---|---|
| Ultra | 400,000 | 10,000 | No |
| Premium SSD v2 | 80,000 | 2,000 | No |
| Premium SSD | 20,000 | 900 | Yes |
| Standard SSD | 6,000 | 750 | Yes |
| Standard HDD | 2,000 | 500 | Yes, until September 8, 2028 |

The VM has its own limit too. The lower one counts.

## Load balancers

| | Works with | Where |
|---|---|---|
| Load Balancer | TCP and UDP | One region or global |
| Application Gateway | Web traffic | One region |
| Front Door | Web traffic | Global |
| Traffic Manager | DNS names only | Global |

The *Basic* Load Balancer ended on September 30, 2025.

Sources: [disks](https://learn.microsoft.com/en-us/azure/virtual-machines/disks-types), [storage copies](https://learn.microsoft.com/en-us/azure/storage/common/storage-redundancy), [VPN sizes](https://learn.microsoft.com/en-us/azure/vpn-gateway/about-gateway-skus), [peering](https://learn.microsoft.com/en-us/azure/virtual-network/virtual-network-peering-overview), [load balancing](https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/load-balancing-overview).
