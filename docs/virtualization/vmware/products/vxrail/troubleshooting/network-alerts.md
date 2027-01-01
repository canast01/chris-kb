---
description: "VxRail network alerts: NIC status, VDS health, switch checks and alarm reset, from Dell's documentation."
tags:
  - troubleshooting
  - vxrail
search:
  boost: 1.5

---
# VxRail — Network Alerts

<div class="kb-summary">
First checks for VxRail network alerts: NIC status in VxRail Manager and the API, distributed switch and uplink health, switch-side configuration with Dell's VDS and LAG verification steps, and resetting uplink redundancy alarms after fixing.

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
n_s: "Alert"
n_c: "First check"
n_f: "Fix or\nDell SR"
n_s -> n_c
n_c -> n_f
```

- Collect a log bundle before changing anything, if the issue may need Dell support.

## First Checks

| Check | Detail |
|---|---|
| NIC status | VxRail Manager physical views; `link_status`, `link_speed` in `/hosts` |
| VDS | Distributed switch health and uplinks in vSphere |
| Switch side | Ports, VLANs and LAG per Dell's guide and the Network Planning Guide |
| Discovery issues | IPv6 multicast on the management VLAN |
| After the fix | Reset the vSphere uplink redundancy alarms |

## Verify

- The alert clears and VxRail health is green

---

## See also

- [VxRail — Common Issues](../common-issues/)
- [VxRail — Diagnostics](diagnostics.md)
- [VxRail — Escalation](escalation.md)
- [VxRail Troubleshooting](index.md)
- [VxRail — Architecture](../../architecture/)
- [VxRail — Deploy](../../deploy/)
- [VxRail Operations](../../operations/)
- [VxRail Security](../../security/)
