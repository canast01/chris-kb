---
description: "VxRail 8.0.x command quick reference: /mystic tools, documented VxRail API paths and Dell PowerShell module cmdlets, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — Command Quick Reference

<div class="kb-summary">
Quick reference for VxRail commands Dell documents: VxRail Manager tools under /mystic, the VxRail REST API under /rest/vxm/v1, and the cmdlets in Dell's VxRail PowerShell module (Get-SystemInfo, Get-Hosts, Get-Requests and others).

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Overview

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page used PowerShell cmdlets and API paths that aren't in Dell's documents; they've
been replaced. The fuller page is [CLI Reference](../operations/cli-reference.md).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "/mystic tools"
n_d: "VxRail Manager"
n_b: "REST API\n/rest/vxm/v1"
n_c: "PowerShell module"
n_a -> n_d
n_b -> n_d
n_c -> n_b
```

## VxRail Manager

| Command | Use |
|---|---|
| `/mystic/generateLogBundle` | Full log bundle (as root, after logging in as mystic) |
| `mcp_python vxm_backup_restore.py -b` | VxRail Manager backup, from `/mystic/vxm_backup_restore/` (8.0.300 and later) |

## REST API

| Path | Use |
|---|---|
| `GET /rest/vxm/v1/system` | Version, health, connectivity, drift |
| `GET /rest/vxm/v1/cluster` | Cluster details |
| `GET /rest/vxm/v1/hosts` | Nodes with disks, NICs and firmware |
| `GET /rest/vxm/v1/requests/<id>` | Status of a long-running request |
| `POST /rest/vxm/v1/support/logs` | Log bundle |
| `POST /rest/vxm/v1/lcm/upgrade` | Upgrade |

## PowerShell Module

Dell's cookbook shows these cmdlets from its VxRail PowerShell module: `Get-SystemInfo`, `Get-Hosts`,
`Get-SystemClusterHosts`, `Get-SystemAvailableHosts`, `Get-Requests`, `Get-SupportLogs`, `Start-LcmUpgrade`,
`Start-ClusterShutdown`, `Remove-ClusterHost`. Check the module's help for parameters in your version.

---

## See also

- [VxRail — Overview](../../../)
