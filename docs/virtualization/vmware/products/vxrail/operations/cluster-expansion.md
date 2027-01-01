---
description: "VxRail cluster expansion: discovery, the expansion workflow, multinode expansion and known issues, from Dell's documentation."
tags:
  - operations
  - vxrail

---
# VxRail — Cluster Expansion

<div class="kb-summary">
Expanding a VxRail cluster: power on new nodes, which VxRail Manager discovers with Loudmouth (IPv6 multicast on the management VLAN), then run Expand a cluster; up to six nodes can be added in parallel.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page were an unfinished template with empty command tables; it's been rewritten.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Rack, cable,\npower on"
n_b: "Loudmouth\ndiscovery"
n_c: "Expand a cluster"
n_d: "Verify"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

- New nodes must be cabled to the management VLAN with IPv6 multicast working, so Loudmouth can discover them.
- Check the release notes for node-addition issues in your version (for example VXP-89080 and VXP-88972, fixed in 8.0.330).

## Steps

1. Power on the new nodes; VxRail Manager shows them as available (`GET /rest/vxm/v1/system/available-hosts`).
2. In VxRail Manager, **Expand a cluster** and follow the wizard.
3. Multinode expansion adds up to six nodes in parallel.
4. After adding or replacing nodes, Dell's guide covers remediating the CPU core count if needed.

## Verify

- New hosts are in the cluster and health is green

---

## See also

- [VxRail — Backup & Restore](backup-restore.md)
- [VxRail — CLI Reference](cli-reference.md)
- [VxRail Daily Checks](daily-checks.md)
- [VxRail Operations](index.md)
- [VxRail — Architecture](../../architecture/)
- [VxRail — Deploy](../../deploy/)
- [VxRail Security](../../security/)
- [VxRail Troubleshooting](../../troubleshooting/)
