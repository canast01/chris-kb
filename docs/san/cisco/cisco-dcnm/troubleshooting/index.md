---
tags:
  - cisco
  - san
  - dcnm
  - troubleshooting
description: "Cisco DCNM troubleshooting: common issues, known issues, diagnostics and how to open a support case."
---
# Cisco DCNM — Troubleshooting

<div class="kb-summary">
A switch isn't shown, zoning fails, or the page doesn't open. Start here.

*Applies to: Cisco DCNM 11.x (no longer supported)*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="common-issues/">
  <strong>Common Issues</strong>
  <span>Symptom, cause and fix.</span>
</a>

<a class="kb-card" href="known-issues/">
  <strong>Known Issues</strong>
  <span>Known faults, and what to do about them.</span>
</a>

<a class="kb-card" href="diagnostics/">
  <strong>Diagnostics</strong>
  <span>Commands and logs that show the cause.</span>
</a>

<a class="kb-card" href="escalation/">
  <strong>Escalation</strong>
  <span>What to send to Cisco, and how urgent it is.</span>
</a>

</div>

!!! danger "DCNM is no longer supported"
    Cisco's support ended on **30 April 2026** ([Cisco's notice](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html)). There are no more security fixes. Its successor runs on [Nexus Dashboard](../../nexus-dashboard/index.md). Use these pages only until you have moved.

**First ask: is the SAN broken, or only DCNM?** Sign in to an MDS switch directly. If `show flogi database` looks normal, your servers are fine, and you can do the work [on the switch](../../mds/operations/procedures.md).
