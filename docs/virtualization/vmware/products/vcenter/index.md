---
tags:
  - vcenter
  - vmware
  - vsphere-8
description: "vCenter Server manages all ESXi hosts, clusters and virtual machines in one place."
---
# vCenter Server

<div class="kb-summary">
vCenter manages all your ESXi hosts and virtual machines in one place.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="architecture/"><strong>Architecture</strong><span>How it works, what it connects to, and our standards.</span></a>
<a class="kb-card" href="deploy/"><strong>Deploy</strong><span>Install the appliance, and add your hosts.</span></a>
<a class="kb-card" href="operations/"><strong>Operations</strong><span>Health checks, daily tasks, commands, upgrades and backup.</span></a>
<a class="kb-card" href="security/"><strong>Security</strong><span>Who gets in, who may do what, encryption and hardening.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Common problems, diagnosis, and getting help.</span></a>
<a class="kb-card" href="learning-path/"><strong>Learning Path</strong><span>New to vCenter Server? Read the pages in this order.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
u: "Administrators,\nbackup, scripts"
v: "vCenter"
c: "Clusters of\nESXi hosts"
m: "Virtual machines"
u -> v -> c -> m
```

