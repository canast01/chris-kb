---
tags:
  - operations
  - vmware
  - vxrail
description: "VxRail commands and API calls from Dell guides: log bundle, backup of VxRail Manager, REST API paths and the PowerShell module."
---
# VxRail — CLI Reference

<div class="kb-summary">
The VxRail commands and API calls that Dell describes.

*Applies to: Dell VxRail 8.0.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
w: "What do\nyou need?" {shape: diamond}
m: "Logs or backup:\nVxRail Manager"
a: "Health or jobs:\nREST API"
e: "ESXi or vSAN:\nBroadcom tools"
w -> m
w -> a
w -> e
```
## Before you begin

- Most work is in the **vSphere Client**, below *VxRail*. You seldom need commands
- **Reading** is safe. The calls marked with ⚠ change the cluster

## On VxRail Manager

Sign in as `mystic`, and then change to root with `su`.

| Command | What it does |
|---|---|
| `/mystic/generateLogBundle` | collects all logs. You find them in `/tmp/mystic/dc/` |
| `date` | shows the time zone, for planned backups |

Make a backup of VxRail Manager:

```bash
cd /mystic/vxm_backup_restore/
mcp_python vxm_backup_restore.py -b
```

On 8.0.240 and older, it's `python` and not `mcp_python`.

## REST API

All paths start with `/rest/vxm/v1`. You sign in with a vCenter account.

| Call | What it does |
|---|---|
| `GET /system` | version, health, connection, changes from the standard |
| `GET /cluster` | the cluster |
| `GET /hosts` | nodes with disks, network cards and firmware |
| `GET /system/cluster-hosts` | nodes in the cluster |
| `GET /system/available-hosts` | new nodes that it found |
| `GET /requests/<id>` | state of a long job |
| `POST /support/logs` | makes a log bundle |
| ⚠ `POST /lcm/upgrade` | **starts an update** |
| ⚠ `POST /cluster/remove-host` | **removes a node** |
| ⚠ `POST /cluster/shutdown` | **shuts down the cluster** |

Examples: [Scripts](scripts.md).

## PowerShell

Dell's cookbook shows a VxRail module:

- Read: `Get-SystemInfo`, `Get-Hosts`, `Get-SystemClusterHosts`, `Get-SystemAvailableHosts`, `Get-Requests`, `Get-SupportLogs`
- ⚠ Change: `Start-LcmUpgrade`, `Start-ClusterShutdown`, `Remove-ClusterHost`

The cookbook is from 2020. Look at `Get-Help` for your version.

Sources: Dell *VxRail 8.0.x Administration Guide* (Rev. 15, June 2026), *Release Notes* (to 8.0.390) and *RESTful API Cookbook* (August 2020). Nothing was run on a real system.

## See also

- [Procedures](procedures.md)
- [Scripts](scripts.md)
- [Health Checks](health-checks.md)
