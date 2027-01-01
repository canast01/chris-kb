---
description: "How VxRail 8.0.x works: VxRail Manager, Loudmouth discovery, CVS, failure tolerance and log bundles, from Dell's documentation."
tags:
  - architecture
  - vmware
  - vxrail

---
# VxRail — How It Works

<div class="kb-summary">
How VxRail works: VxRail Manager runs as a VM and vCenter plug-in, discovers new nodes with Loudmouth (IPv6 multicast on the management VLAN), automates day 0 to day 2 tasks, monitors hardware, and tracks compliance with Continuously Validated State; vSAN policy tolerates one failure by default.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Components

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_l: "Loudmouth discovery\n(IPv6 multicast)"
n_m: "VxRail Manager VM"
n_c: "Cluster build,\nexpansion, LCM"
n_h: "Hardware health,\nCVS drift"
n_l -> n_m
n_m -> n_c
n_m -> n_h
```

| Component | Role |
|---|---|
| VxRail nodes | PowerEdge-based servers with ESXi and local vSAN drives (or none, for dynamic nodes) |
| VxRail Manager | VM and vCenter plug-in: deployment, expansion, hardware views, updates, log bundles |
| vCenter | VxRail-managed or customer-managed |
| Top-of-rack switches | Required for cluster networking |

## Behaviour

- **Discovery:** Loudmouth runs on each ESXi host and on VxRail Manager and finds unconfigured nodes using IPv6 multicast
  on the management VLAN.
- **Expansion:** new nodes are detected when powered on; multinode expansion adds up to six nodes in parallel.
- **Failure tolerance:** the default vSAN policy tolerates one failure (a node, or a drive group within one node, or one
  network port).
- **Continuously Validated State (CVS):** reports drift from the validated component versions.
- **Software bundle:** VxRail Manager, vCenter, vSAN and vSphere; Broadcom components start with 60-day temporary
  licences.

---

## See also

- [VxRail — Cluster Software Stack and Data Plane](../cluster-software-stack/)
- [VxRail — Design Standards](../design-standards/)
- [VxRail — Deploy](../../deploy/)
- [VxRail — Integrations](../integrations/)
