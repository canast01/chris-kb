---
description: "VxRail 8.0.x commands: mystic login, log bundles, backups and the VxRail API, from Dell's documentation."
tags:
  - operations
  - vmware
  - vxrail

---
# VxRail — CLI Reference

<div class="kb-summary">
Command-line tools Dell documents for VxRail 8.0.x: log in to VxRail Manager as mystic and su to root, then /mystic/generateLogBundle for log bundles and /mystic/vxm_backup_restore/ for backups; most other tasks use VxRail Manager in the vSphere Client or the VxRail API.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page used `esxcli` commands that don't exist, a PowerCLI cmdlet that doesn't exist
and an undocumented system-info tool; they've been removed. For vSphere and vSAN commands, use Broadcom's documentation.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_s: "VxRail Manager\nconsole or SSH"
n_m: "mystic"
n_r: "su root"
n_c: "/mystic tools"
n_s -> n_m
n_m -> n_r
n_r -> n_c
```

## VxRail Manager Commands

| Command | Use |
|---|---|
| `/mystic/generateLogBundle` (or `generateLogBundle.py`) | Full log bundle (VxRail Manager, vCenter, ESXi, iDRAC, platform); saved under `/tmp/mystic/dc/` |
| `cd /mystic/vxm_backup_restore/; mcp_python vxm_backup_restore.py -b` | Back up VxRail Manager (8.0.300 and later; `python` on 8.0.240 and earlier) |
| `date` | VxRail Manager time zone, for backup schedules |

## VxRail API

| Path | Use |
|---|---|
| `GET /rest/vxm/v1/system` | Version, health, connectivity, drift |
| `GET /rest/vxm/v1/cluster` | Cluster details |
| `GET /rest/vxm/v1/hosts` | Nodes, disks, NICs, firmware |
| `GET /rest/vxm/v1/system/available-hosts`, `/system/cluster-hosts` | Discovered and cluster hosts |
| `POST /rest/vxm/v1/lcm/upgrade` | Upgrade |
| `POST /rest/vxm/v1/support/logs` | Log bundle |
| `POST /rest/vxm/v1/cluster/remove-host`, `/cluster/shutdown` | Remove a node, shut down |
| `GET /rest/vxm/v1/requests/<id>` | Status of a long-running request |

The API uses basic authentication with a vCenter SSO account.

---

## See also

- [VxRail — Procedures](../procedures/)
- [VxRail Appliance — Scripts](../scripts/)
- [VxRail — Health Checks](../health-checks/)
