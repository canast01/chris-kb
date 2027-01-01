---
tags:
  - troubleshooting
  - vcenter
  - vmware
  - vsphere-8
description: "Fix vCenter Server problems: common faults, diagnosis, known issues and getting help."
---
# vCenter Server — Troubleshooting

<div class="kb-summary">
You can't sign in, or a service doesn't start? Start here.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="common-issues/"><strong>Common Issues</strong><span>Services, certificates and lost hosts.</span></a>
<a class="kb-card" href="diagnostics/"><strong>Diagnostics</strong><span>Disk space, services, logs, DNS and time.</span></a>
<a class="kb-card" href="known-issues/"><strong>Known Issues</strong><span>Known faults, with affected versions.</span></a>
<a class="kb-card" href="escalation/"><strong>Escalation</strong><span>What to collect for Broadcom, and how to open a case.</span></a>
</div>

**First step,** on the appliance. A full disk is a common cause:

```bash
df -h
service-control --status --all
```
