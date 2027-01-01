---
tags:
  - troubleshooting
  - vmware
  - vsan
  - vsphere-8
description: "Fix vSAN problems: common faults, diagnosis, known issues and getting help."
---
# vSAN — Troubleshooting

<div class="kb-summary">
Objects are unhealthy, or storage is slow? Start here.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="common-issues/"><strong>Common Issues</strong><span>Disks, space, network and speed.</span></a>
<a class="kb-card" href="diagnostics/"><strong>Diagnostics</strong><span>Health, objects and network.</span></a>
<a class="kb-card" href="known-issues/"><strong>Known Issues</strong><span>Real faults from Broadcom, with fixes.</span></a>
<a class="kb-card" href="escalation/"><strong>Escalation</strong><span>What to collect for Broadcom, and how to open a case.</span></a>
</div>

!!! danger "Before you restart or remove anything"
    Look at *Cluster → Monitor → vSAN → Resyncing Objects*. If vSAN is still copying, **wait**. A second host that goes away now can make data unavailable.
