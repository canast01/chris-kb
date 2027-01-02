---
tags:
  - vmware
  - vsan
  - vsphere-8
description: "vSAN makes one shared storage out of the disks in your ESXi hosts, with copies on several hosts."
---
# vSAN

<div class="kb-summary">
vSAN makes one shared storage out of the disks in your ESXi hosts. You don't need a separate storage system.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="architecture/"><strong>Architecture</strong><span>How it works, what it connects to, and our standards.</span></a>
<a class="kb-card" href="deploy/"><strong>Deploy</strong><span>From empty servers to a tested cluster.</span></a>
<a class="kb-card" href="operations/"><strong>Operations</strong><span>Health checks, daily tasks, commands, upgrades and backup.</span></a>
<a class="kb-card" href="security/"><strong>Security</strong><span>Who gets in, who may do what, encryption and hardening.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Common problems, diagnosis, and getting help.</span></a>
<a class="kb-card" href="learning-path/"><strong>Learning Path</strong><span>New to vSAN? Read the pages in this order.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Host 1:\nits disks"
b: "Host 2:\nits disks"
c: "Host 3:\nits disks"
s: "One vSAN datastore"
m: "Virtual machines"
a -> s
b -> s
c -> s
s -> m
```

