---
tags:
  - architecture
  - nsx
  - nsx-4
  - vmware
description: "How NSX is built: managers, hosts, Edge nodes, and Tier-0 and Tier-1 gateways."
---
# NSX — Architecture

<div class="kb-summary">
How NSX is built, and which part does what.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Tunnels, gateways, and the way of a packet.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Routers, Active Directory, vCenter and logs.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Gateways, Edge clusters and firewall rules.</span></a>
<a class="kb-card" href="ports/"><strong>Ports</strong><span>Which firewall ports it needs.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
v: "Virtual machine"
f: "Firewall at its\nnetwork card"
1: "Tier-1 gateway:\none team or app"
0: "Tier-0 gateway"
p: "Physical network"
v -> f -> 1 -> 0 -> p
```


## The Parts

| Part | Where it runs | What it does |
|---|---|---|
| NSX Manager | 3 virtual machines | Stores the settings, and sends them out |
| Hosts | Each ESXi server | Networks, routing between them, and the firewall |
| Edge nodes | 2 or more, virtual or physical | The way to the outside, NAT and VPN |
| Tier-0 gateway | Edge nodes and hosts | Connects to your physical routers |
| Tier-1 gateway | Hosts. With services such as NAT, also Edge nodes | Connects the networks of one team or application |

**If all managers are down, traffic keeps flowing** with the last rules. You just can't change anything.
