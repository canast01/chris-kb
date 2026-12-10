---
description: "VxRail 8.0.x design: cluster types, vSAN OSA and ESA, and vCenter management options, from Dell's documentation."
tags:
  - architecture
  - vmware
  - vxrail

---
# VxRail — Design Standards

<div class="kb-summary">
VxRail cluster types from Dell's guide: standard vSAN clusters (3 to 64 nodes), dynamic node clusters (2 to 64 nodes, external storage), stretched clusters and 2-node clusters (both with a witness), and satellite nodes; vCenter can be VxRail-managed or customer-managed.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Cluster Types

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system.

```mermaid
flowchart LR
    S["Standard vSAN<br/>3-64 nodes"]
    D["Dynamic nodes<br/>2-64, external storage"]
    X["Stretched / 2-node<br/>+ witness"]
    T["Satellite nodes"]
```

| Type | Detail |
|---|---|
| Standard (vSAN) | 3 to 64 nodes; vSAN OSA, or ESA on 8.0.x (not 8.0.010) |
| Dynamic node | 2 to 64 nodes with no local drives; PowerStore, PowerMax, Unity, PowerFlex, FC or vSAN HCI Mesh |
| Stretched | Two sites with synchronous vSAN; needs a witness and strict networking |
| 2-node | Small sites; needs a witness; not on 8.0.010; can convert to a 3-node cluster |
| Satellite node | Single node managed by a central VxRail cluster; needs one IP address |

## vCenter Options

| Type | Use |
|---|---|
| VxRail-managed | Default for internal clusters; not for stretched or external clusters |
| Customer-managed | Regular, stretched and 2-node clusters; preferred for stretched clusters; one vCenter can manage several clusters |

See Dell's **VxRail Network Planning Guide** for network design.

---

## See also

- [VxRail — How It Works (VMware Platform)](../how-it-works/)
- [VxRail — Deploy](../../deploy/)
