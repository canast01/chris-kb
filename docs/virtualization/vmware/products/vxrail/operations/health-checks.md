---
description: "VxRail 8.0.x health checks: vSphere Client views, connectivity heartbeat, CVS, upgrade readiness and API status, from Dell's documentation."
tags:
  - operations
  - vmware
  - vxrail

---
# VxRail — Health Checks

<div class="kb-summary">
Health checks for VxRail 8.0.x from Dell's guide: VxRail health, drives and nodes in the vSphere Client, the service connectivity heartbeat, Continuously Validated State drift, the LCM upgrade readiness indicator, and the VxRail API system and host status.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page used `esxcli` and PowerCLI commands that don't exist; they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "VxRail health\nin vSphere Client"
n_b: "Connectivity\nheartbeat"
n_c: "CVS drift"
n_d: "API status"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Run This Routine

1. In the vSphere Client, the cluster's **VxRail** views: health, status and events; drives; nodes.
2. **VxRail > Support**: the service connectivity heartbeat is recent.
3. Continuously Validated State shows no drift, and the upgrade readiness indicator isn't red.
4. Through the VxRail API (curl asks for the password, so it stays out of history):

```bash
curl -s --cacert "$CA" --user administrator@vsphere.local https://vxm.example.local/rest/vxm/v1/system
curl -s --cacert "$CA" --user administrator@vsphere.local https://vxm.example.local/rest/vxm/v1/hosts
```

```text title="What to look for"
/system returns version, health, vc_connected, network_connected, number_of_host and baseline_drifted; /hosts lists
each node with health, operational_status and its disks and NICs. Anything other than healthy, a drifted baseline, or
an error or empty reply needs a look in the vSphere Client.
```

## Verify

- No critical alerts, recent heartbeat, no drift, all hosts healthy

---

## See also

- [VxRail — Common Issues](../../troubleshooting/common-issues/)
- [VxRail — Procedures](../procedures/)
- [VxRail — CLI Reference](../cli-reference/)
