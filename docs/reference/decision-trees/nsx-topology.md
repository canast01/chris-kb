---
tags:
  - vmware
  - nsx
  - decision-tree
description: "Choose an NSX design: one or more Tier-0 gateways, active-active or active-standby, Edge node size and number, BGP or static routes."
---
# NSX Topology Decision Tree

<div class="kb-summary">
How should traffic leave NSX? Choose the gateways, the mode and the size of the Edge nodes.

*Applies to: NSX 4.x and 9.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Must customers\nbe separate?" {shape: diamond}
o: "One Tier-0, and\none Tier-1 per zone"
i: "Own Edge\nnodes too?" {shape: diamond}
v: "VRF gateways on\none Tier-0"
t: "A Tier-0 for\neach customer"
q -> o: "no"
q -> i: "yes"
i -> v: "no"
i -> t: "yes"
```

**Start simple.** One Tier-0 with a few Tier-1 gateways is enough for most companies. You can add more later.

## Active-Active or Active-Standby?

| | Active-active | Active-standby |
|---|---|---|
| Edge nodes that carry traffic | All, up to 8 | One. The other one waits |
| Good for | A lot of traffic in and out | VPN, or simple setups |
| NAT and firewall on the Tier-0 | Only in *stateful* mode, from 4.0.1.1 | Yes |

- **The usual design:** Tier-0 active-active, and NAT or firewall on the **Tier-1**
- *Stateful* active-active needs an **even** number of Edge nodes. It can't do VPN ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/advanced-network-management/tier-0-gateways/stateful-services-on-tier-0-and-tier-1-gateways.html))
- You can't change the mode easily later. Decide before you build

## How Big Are the Edge Nodes?

| Size | CPU, memory | For |
|---|---|---|
| Small | 2, 4 GB | Tests only |
| Medium | 4, 8 GB | Less than 2 Gbit/s, without layer 7 |
| Large | 8, 32 GB | 2 to 10 Gbit/s. **Good default for production** |
| Extra Large | 16, 64 GB | Several Gbit/s with layer 7 load balancer or VPN |
| Physical server | | The most traffic, and the fastest failover |

Source: [Edge requirements](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-0/installation-guide/preparing-for-installation/system-requirements/nsx-edge-vm-system-requirements.html).

## Rules

- **At least two Edge nodes, on two different hosts.** Otherwise one failed host stops all traffic
- **BGP in production.** It notices a broken path. Static routes are fine for small sites
- The network between hosts needs an MTU of at least 1600
- Load balancer and VPN don't work on a VRF gateway. Put them on a Tier-1

## See also

- [NSX design standards](../../virtualization/vmware/products/nsx/architecture/design-standards.md)
- [Network map](../interaction-map/network.md)
- [Decision trees](index.md)
