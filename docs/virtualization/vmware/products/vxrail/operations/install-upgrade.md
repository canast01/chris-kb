---
description: "VxRail 8.0.x upgrades: LCM workflow, Update Advisor Report, prechecks, connected and disconnected clusters and the upgrade API, from Dell's documentation."
tags:
  - operations
  - vmware
  - vxrail

---
# VxRail — Install and Upgrade

<div class="kb-summary">
Upgrading VxRail 8.0.x with the LCM workflow (8.0.110 and later): plan with the Update Advisor Report and upgrade readiness indicator, remediate, run the upgrade from VxRail Manager or the API, then validate; disconnected clusters upload small precheck files first.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page used API paths that aren't in Dell's documents; they've been removed.

- Back up VxRail Manager and vCenter, and check health.
- Read the release notes and the Update Advisor Report for the target version.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_p: "Plan: Update\nAdvisor Report"
n_r: "Remediate"
n_u: "Run upgrade"
n_v: "Validate"
n_p -> n_r
n_r -> n_u
n_u -> n_v
```

## Install

See [Deploy](../deploy/index.md).

## LCM Workflow

1. **Plan.** Connected clusters get the bundle information automatically; prechecks run every 24 hours against the
   target. The readiness indicator is green, yellow or red. The Update Advisor Report shows readiness, duration
   estimates, last backup, precheck results with KB links and component drift; it can be exported.
2. **Disconnected clusters.** Download the two small files (latest prechecks and the target bundle's metadata) from
   Dell Support and upload them in the local update workflow to get the report.
3. **Remediate** anything the report flags.
4. **Run** the upgrade in VxRail Manager after downloading the full bundle, or with `POST /rest/vxm/v1/lcm/upgrade`
   (check progress with `/rest/vxm/v1/requests/<id>`).
5. **Validate** health and versions afterwards.

From 8.0.210, vLCM enablement adds more options. Some 17G nodes need TPM 2.0 steps first (see the guide).

## Verify

- VxRail Manager shows the target version and health is green

---

## See also

- [VxRail — Health Checks](../health-checks/)
- [VxRail — Common Issues](../../troubleshooting/common-issues/)
- [VxRail — Procedures](../procedures/)
