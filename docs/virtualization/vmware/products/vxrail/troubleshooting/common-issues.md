---
description: "VxRail 8.0.x common issues: passwords, discovery, upgrades, VxRail Manager, drift and connectivity, from Dell's documentation."
tags:
  - troubleshooting
  - vmware
  - vxrail
search:
  boost: 1.5

---
# VxRail — Common Issues

<div class="kb-summary">
Common VxRail 8.0.x problems and first checks from Dell's guide: health monitoring muted by expired passwords, nodes not discovered (IPv6 multicast), upgrade readiness red, VxRail Manager unreachable, drift reported by CVS, and stale service connectivity.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "Symptom"
n_c: "First check"
n_f: "Fix"
n_s -> n_c
n_c -> n_f
```

| Symptom | First check |
|---|---|
| Health monitoring muted, password alerts | A management account password changed or expired; update it in VxRail Manager |
| New node not discovered | IPv6 multicast on the management VLAN (Loudmouth discovery); node powered on |
| Upgrade readiness red or yellow | The Update Advisor Report's precheck results and KB links |
| CVS reports drift | Components differ from the validated baseline; plan remediation with LCM |
| No recent connectivity heartbeat | Service connectivity (direct or secure connect gateway) under VxRail > Support |
| VxRail Manager VM problems | Dell's guide has a procedure to restore the VxRail Manager VM; keep backups current |
| Node removal blocked | Cluster health, and capacity, CPU and memory left after removal |

---

## See also

- [VxRail — Diagnostics](../diagnostics/)
- [VxRail — Escalation](../escalation/)
- [VxRail — Health Checks](../../operations/health-checks/)
