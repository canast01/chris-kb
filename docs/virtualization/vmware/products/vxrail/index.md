---
description: "Dell VxRail 8.0.x: cluster types, VxRail Manager, lifecycle updates, backups, log bundles and the VxRail API, from Dell's documentation."
title: VxRail
tags:
  - vxrail

---
# Dell VxRail

<div class="kb-summary">
Dell VxRail is a hyperconverged system built on PowerEdge nodes running VMware vSphere and vSAN, managed by VxRail Manager (a vCenter plug-in) that automates deployment, expansion, health monitoring and full-stack lifecycle updates. These pages cover VxRail 8.0.x through 8.0.390.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

<!-- b1-vx -->
These pages are based on Dell's VxRail 8.0.x documentation. Earlier versions of this section used `esxcli` and
PowerCLI commands that don't exist, an undocumented system-info tool and several `/rest/vxm` paths that aren't
in Dell's API documents; they've been rewritten.
VxRail 7.0.x is end of life.

<div class="kb-grid kb-grid-5">
<a class="kb-card" href="architecture/"><strong>Architecture</strong><span>How it works, integrations, and design standards.</span></a>
<a class="kb-card" href="architecture/design-standards/"><strong>Design Standards</strong><span>Cluster types, vCenter options and network plan.</span></a>
<a class="kb-card" href="lifecycle/"><strong>Lifecycle</strong><span>Version matrix, upgrade paths, EOL tracking, and refresh planning.</span></a>
<a class="kb-card" href="deploy/">
  <strong>Deploy</strong>
  <span>Installation, initial configuration, and deployment procedures.</span>
</a>

<a class="kb-card" href="operations/"><strong>Operations</strong><span>Daily checks, health monitoring, maintenance tasks, and runbooks.</span></a>
<a class="kb-card" href="operations/cli-reference/"><strong>CLI Reference</strong><span>Log bundle, backup, REST API and PowerShell.</span></a>
<a class="kb-card" href="operations/scripts/"><strong>Scripts</strong><span>Read the state with the API, and check before an update.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Common issues, diagnostic commands, log locations, and error codes.</span></a>
<a class="kb-card" href="architecture/integrations/"><strong>Integration</strong><span>vCenter, Dell support, external storage and NSX.</span></a>
<a class="kb-card" href="security/"><strong>Security</strong><span>Hardening checklist, RBAC, encryption, audit logging, and compliance.</span></a>
<a class="kb-card" href="vendor-support/"><strong>Vendor Support</strong><span>Opening a case, information to collect, support portal, and SLA tiers.</span></a>
<a class="kb-card" href="field-reference/"><strong>Field Reference</strong><span>Node part numbers, slot layout, LED codes, and drive replacement mapping.</span></a>
<a class="kb-card" href="operations/health-checks/"><strong>Health Checks</strong><span>A short routine for the health of the cluster.</span></a>
<a class="kb-card" href="support-notes/"><strong>Support Notes</strong><span>Known issues, Dell support case tips, log bundle collection, and KB article links.</span></a>
<a class="kb-card" href="technical-deep-dive/"><strong>Technical Deep Dive</strong><span>Internal architecture, vSAN witness placement, network stack, and boot sequence detail.</span></a>
<a class="kb-card" href="vxrail-manager/"><strong>VxRail Manager</strong><span>VxRail Manager UI, API, upgrade orchestration, and credential management.</span></a>
<a class="kb-card" href="hardware/"><strong>Hardware</strong><span>Node families, part numbers, slot layout, LED codes, and drive replacement mapping.</span></a>
<a class="kb-card" href="rasr/"><strong>RASR</strong><span>Reset Appliance to Shipping Requirements — factory reset procedure and recovery workflow.</span></a>
</div>
