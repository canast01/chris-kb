---
description: "VxRail 8.0.x scripts: VxRail API authentication, documented paths, request tracking and credential handling, from Dell's API documentation."
tags:
  - operations
  - vmware
  - vxrail

---
# VxRail — API Scripting

<div class="kb-summary">
Scripting VxRail 8.0.x with the VxRail REST API at /rest/vxm/v1, using a vCenter SSO account with basic authentication: read system, cluster and host status, and track long-running jobs with /requests/<id>; never put passwords in commands.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page used API paths that aren't in Dell's documents (support bundle, SupportAssist
status, prechecks and bundle paths); they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "vCenter SSO account"
n_b: "GET /system, /hosts"
n_c: "POST job"
n_d: "Poll /requests/id"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Example

curl asks for the password when only the user name is given, so it isn't saved in history:

```bash
VXM=https://vxm.example.local
curl -s --cacert "$CA" --user administrator@vsphere.local "$VXM/rest/vxm/v1/system" | jq '{version, health}'
```

```text title="Example output (from Dell's cookbook, an older system with a problem)"
{
  "version": "4.7.410-26153554",
  "health": "Critical"
}
```

## Guidance

- Use a dedicated vCenter account with only the rights the task needs.
- Long-running calls (upgrade, log bundle, node removal) return a request ID; poll `/rest/vxm/v1/requests/<id>`.
- Treat errors and empty output as UNKNOWN, not healthy.
- Dell's cookbook also shows Ansible and PowerShell examples for the same endpoints.

---

## See also

- [VxRail — CLI Reference](../cli-reference/)
- [VxRail — Procedures](../procedures/)
