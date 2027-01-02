---
tags:
  - nsx
  - nsx-4
  - vmware
description: "NSX makes networks and firewalls in software for virtual machines, without changing the physical switches."
---
# NSX

<div class="kb-summary">
NSX makes networks and firewalls in software. A new network for virtual machines then needs no change on the physical switches.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="architecture/"><strong>Architecture</strong><span>How it works, what it connects to, and our standards.</span></a>
<a class="kb-card" href="deploy/"><strong>Deploy</strong><span>Managers, hosts, Edge nodes and the first network.</span></a>
<a class="kb-card" href="operations/"><strong>Operations</strong><span>Health checks, daily tasks, commands, upgrades and backup.</span></a>
<a class="kb-card" href="security/"><strong>Security</strong><span>Who gets in, who may do what, encryption and hardening.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Common problems, diagnosis, and getting help.</span></a>
<a class="kb-card" href="learning-path/"><strong>Learning Path</strong><span>New to NSX? Read the pages in this order.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
m: "NSX Manager:\n3 machines"
h: "ESXi hosts: networks\nand firewall"
e: "Edge nodes:\nthe way out"
r: "Physical router"
m -> h: "rules"
m -> e: "rules"
h -> e -> r: "traffic"
```

