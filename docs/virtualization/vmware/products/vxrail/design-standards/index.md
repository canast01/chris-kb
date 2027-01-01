---
description: "VxRail design requirements: cluster types, vCenter options, networking, vSAN ESA and lifecycle rules, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — Design Requirements

<div class="kb-summary">
VxRail design requirements from Dell's guides: pick a cluster type (3–64 node vSAN, 2–64 dynamic nodes, stretched or 2-node with a witness, satellite), choose VxRail-managed or customer-managed vCenter, plan networks with the Network Planning Guide, and keep updates in VxRail LCM.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page had rules we couldn't find in Dell's documents (for example that every node must be the
same model); they've been replaced.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Cluster type"
n_b: "vCenter option"
n_c: "Network plan"
n_d: "LCM-only updates"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Requirements

| Area | Requirement |
|---|---|
| Cluster size | Standard vSAN 3–64 nodes; dynamic nodes 2–64; 2-node and stretched need a witness |
| vSAN | OSA, or ESA on 8.0.x (not 8.0.010); 8.0.x ESA clusters can mix hardware platforms (see release notes) |
| vCenter | VxRail-managed (internal clusters) or customer-managed (required for stretched and external) |
| Networking | Top-of-rack switches; IPv6 multicast on the management VLAN for discovery; design with Dell's **VxRail Network Planning Guide** |
| Jumbo frames | Supported; Dell's guide has the procedure to configure them |
| Lifecycle | Update the stack with VxRail LCM; CVS reports drift from the validated state |
| Failure tolerance | The default vSAN policy tolerates one failure |
