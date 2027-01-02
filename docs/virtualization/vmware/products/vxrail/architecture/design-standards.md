---
tags:
  - architecture
  - vmware
  - vxrail
description: "Choose a VxRail cluster type and a vCenter option, and plan the network, jumbo frames, updates and failures before you order."
---
# VxRail — Design Standards

<div class="kb-summary">
Choose the cluster type and the vCenter option, and plan the network before you order.

*Applies to: Dell VxRail 8.0.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Cluster type"
b: "2. Who runs\nvCenter?"
c: "3. Network plan"
e: "4. Updates only\nwith VxRail LCM"
a -> b -> c -> e
```
## Cluster Types

| Type | Size | Good to know |
|---|---|---|
| **Standard** with vSAN | 3 to 64 nodes | vSAN OSA, or ESA (not on 8.0.010) |
| **Dynamic nodes** | 2 to 64 nodes | no local disks. Storage from PowerStore, PowerMax, Unity, PowerFlex, FC or another vSAN |
| **Stretched** | two sites | needs a **witness** and a very good network |
| **2 nodes** | small sites | needs a **witness**. Not on 8.0.010. Can grow to 3 nodes |
| **Satellite node** | one node | managed by a central VxRail cluster |

## Who Runs vCenter?

- **VxRail-managed:** the normal choice. Not for stretched clusters, and not for an external vCenter
- **Customer-managed:** your own vCenter, for one or more clusters. Use it for stretched clusters

## Plan

| What | Know this |
|---|---|
| Network | VxRail finds new nodes with **IPv6 multicast** on the management VLAN. Ask the network team early. Plan it with Dell's *VxRail Network Planning Guide* |
| Jumbo frames | possible, not needed. Dell's guide has the steps |
| Updates | always with **VxRail LCM**. Don't patch ESXi or vSAN alone |
| Failures | the normal vSAN policy survives **one** failure. Is that enough for you? |

Sources: Dell *VxRail 8.0.x Administration Guide* (Rev. 15, June 2026), *Release Notes* (to 8.0.390) and *RESTful API Cookbook* (August 2020). Nothing was run on a real system.

## See also

- [How It Works](how-it-works.md)
- [Integrations](integrations.md)
- [Deploy](../deploy/index.md)
