---
tags:
  - nsx
  - nsx-4
  - security
  - vmware
description: "Make NSX safer: sign-in, rights, encryption and hardening."
---
# NSX — Security

<div class="kb-summary">
One wrong firewall rule can cut off everything, also vCenter itself.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="authentication/"><strong>Authentication</strong><span>Users, tokens and certificates.</span></a>
<a class="kb-card" href="access-control/"><strong>Access Control</strong><span>Roles, and who may change rules.</span></a>
<a class="kb-card" href="encryption/"><strong>Encryption</strong><span>Certificates and encrypted traffic.</span></a>
<a class="kb-card" href="hardening/"><strong>Hardening</strong><span>Settings, rules and logs.</span></a>
</div>

!!! warning "Before the last rule says 'drop'"
    Put vCenter on the exclusion list, or allow it first. Otherwise you lock yourself out. **Also add the first NSX Manager by hand:** NSX only adds the ones it deployed itself. You find the list under *Security → Distributed Firewall → Settings* ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/manage-a-firewall-exclusion-list.html)).
