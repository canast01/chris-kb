---
tags:
  - nsx
  - networking
  - architecture
description: "Design your NSX topology: overlay vs VLAN transport, T0/T1 gateway placement, Edge cluster sizing, HA model, and north-south routing type."
---
# NSX Topology Decision Tree

*Applies to: All products*

<div class="kb-summary">
Design your NSX topology: overlay vs VLAN transport, T0/T1 gateway placement, Edge cluster sizing, HA model, and north-south routing type.
</div>

```d2
direction: down

q: "Do tenants need\nseparate routing?" {shape: diamond}
o: "One Tier-0\nTier-1 for each zone" {shape: rectangle}
i: "Must they also have\nseparate Edge nodes?" {shape: diamond}
v: "VRF gateways on\na shared Tier-0" {shape: rectangle}
t: "A Tier-0 and Edge cluster\nfor each tenant" {shape: rectangle}
s: "Stateful services\non the Tier-0?" {shape: diamond}
aa: "Active-active Tier-0\nup to 8 equal paths" {shape: rectangle}
st: "Active-standby Tier-0, or stateful\nactive-active on NSX 4.0.1.1 and later" {shape: rectangle}

q -> o: "No"
q -> i: "Yes"
i -> v: "No"
i -> t: "Yes"
o -> s
v -> s
t -> s
s -> aa: "No"
s -> st: "Yes"
```

## Key design decisions

| Decision | Option A | Option B | Tiebreaker |
|---|---|---|---|
| Tenant model | VRF-Lite (shared T0) | Dedicated T0 per tenant | Strict compliance → dedicated |
| Routing | Static routes | eBGP to ToR | Production → always BGP |
| Edge size | VM: Medium (under 2 Gbps), Large (2–10 Gbps), Extra Large (more, or Layer 7 services) | Bare-metal | Small is for proof of concept only |
| T0 HA | Active/Standby | Active/Active (ECMP) | Stateful NAT → Active/Standby, or stateful Active/Active |

## Important constraints

- **ECMP** needs an active-active T0. It works with BGP **and** with static routes, up to 8 paths. See the [NSX Reference Design Guide](https://nsx.techzone.vmware.com/resource/nsx-reference-design-guide).
- **Stateful services** normally run on one active Edge, so put them on an active-standby gateway. NSX 4.0.1.1 and later can also run some of them, such as NAT and firewall, on stateful active-active gateways.
- **Bare-metal Edge** requires a dedicated physical server — cannot share with ESXi hypervisor workloads.
- **VRF-Lite** on a T0 requires NSX 3.1+ and separate uplink interfaces per VRF.
- Minimum Edge cluster size for production: **2 nodes** (HA). For ECMP: **2–8 nodes**.

## See also

- [NSX Cheat Sheet](../../cheat-sheets/nsx/)
- [NSX Architecture](../../../virtualization/vmware/products/nsx/architecture/)
- [NSX Network Interaction Map](../../interaction-map/network/)
- [Back to Decision Trees](index.md)
