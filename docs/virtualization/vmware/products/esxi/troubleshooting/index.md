---
tags:
  - esxi
  - troubleshooting
  - vmware
  - vsphere-8
description: "Fix ESXi problems: common faults, diagnosis, known issues and getting help."
---
# ESXi — Troubleshooting

<div class="kb-summary">
A host is gone, slow, or lost its storage? Start here.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="common-issues/"><strong>Common Issues</strong><span>Lost storage, slow processor, too little memory.</span></a>
<a class="kb-card" href="diagnostics/"><strong>Diagnostics</strong><span>Logs and live values.</span></a>
<a class="kb-card" href="known-issues/"><strong>Known Issues</strong><span>Real faults from Broadcom, with fixes.</span></a>
<a class="kb-card" href="escalation/"><strong>Escalation</strong><span>What to collect for Broadcom, and how to open a case.</span></a>
</div>

!!! warning "The host is only grey in vCenter?"
    Then its machines are probably still running. **Don't restart the host.** First check if you can reach it: see [Common Issues](common-issues.md).
