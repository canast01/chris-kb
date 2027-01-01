---
description: "VxRail health check routine: vSphere Client views and VxRail API calls with what to look for, from Dell's documentation."
tags:
  - vxrail

---
# VxRail — Health Check Routine

<div class="kb-summary">
A runnable VxRail health routine from Dell's documentation: VxRail health and events in the vSphere Client, the /system and /hosts API calls, connectivity heartbeat, CVS drift, password alerts and backups.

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
n_a: "vSphere Client\nVxRail views"
n_b: "API /system,\n/hosts"
n_c: "Heartbeat, drift"
n_d: "Backup"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Run This Routine

1. In the vSphere Client: VxRail health, status and events; drives; nodes; power supplies; NICs.
2. The VxRail API (curl asks for the password, so it isn't stored):

```bash
curl -s --cacert "$CA" --user administrator@vsphere.local https://vxm.example.local/rest/vxm/v1/system | jq '{version, health, vc_connected, network_connected, baseline_drifted}'
curl -s --cacert "$CA" --user administrator@vsphere.local https://vxm.example.local/rest/vxm/v1/hosts | jq '.[] | {hostname, health, operational_status}'
```

```text title="What to look for"
/system: health not degraded or critical, vc_connected and network_connected true, baseline_drifted false.
/hosts: every node healthy and operational. Errors or empty output mean UNKNOWN, not healthy.
```

3. **VxRail > Support**: recent connectivity heartbeat.
4. No password expiry alerts, and the last VxRail Manager backup succeeded.

## Verify

- All checks pass; see [Health Checks](../operations/health-checks.md) for more detail

---

## See also

- [VxRail — Overview](../../../)
