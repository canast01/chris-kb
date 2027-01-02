---
tags:
  - esxi
  - vmware
  - vsphere-8
description: "ESXi, the VMware system that runs on each server and lets many virtual machines share it."
---
# ESXi

<div class="kb-summary">
ESXi runs directly on a server, and lets many virtual machines share it. Since version 9, its name is ESX.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="architecture/"><strong>Architecture</strong><span>How it works, what it connects to, and our standards.</span></a>
<a class="kb-card" href="deploy/"><strong>Deploy</strong><span>From an empty server to a host in vCenter.</span></a>
<a class="kb-card" href="operations/"><strong>Operations</strong><span>Health checks, daily tasks, commands, upgrades and backup.</span></a>
<a class="kb-card" href="security/"><strong>Security</strong><span>Who gets in, who may do what, encryption and hardening.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Common problems, diagnosis, and getting help.</span></a>
<a class="kb-card" href="learning-path/"><strong>Learning Path</strong><span>New to ESXi? Read the pages in this order.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
v: "vCenter manages\nmany hosts"
e: "ESXi on each server"
m: "Virtual machines"
h: "Processor, memory,\nnetwork, storage"
v -> e
e -> m: "runs"
e -> h: "shares out"
```

