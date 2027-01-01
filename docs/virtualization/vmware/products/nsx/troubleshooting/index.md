---
tags:
  - nsx
  - nsx-4
  - troubleshooting
  - vmware
description: "Fix NSX problems: common faults, diagnosis, known issues and getting help."
---
# NSX — Troubleshooting

<div class="kb-summary">
Machines can't reach each other, or the way out is gone? Start here.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="common-issues/"><strong>Common Issues</strong><span>Tunnels, gateways and firewall rules.</span></a>
<a class="kb-card" href="diagnostics/"><strong>Diagnostics</strong><span>Commands for each part.</span></a>
<a class="kb-card" href="known-issues/"><strong>Known Issues</strong><span>Known faults, with affected versions.</span></a>
<a class="kb-card" href="escalation/"><strong>Escalation</strong><span>What to collect for Broadcom, and how to open a case.</span></a>
</div>

**First step:** use *Plan & Troubleshoot → Traceflow* in NSX Manager. It sends a test packet and shows where it stops, and which firewall rule stopped it.
