---
tags:
  - vmware
  - architecture
description: "How the VMware products work together: which one runs VMs, which one manages, and what still works when one of them is down."
---
# VMware Product Interaction Map

<div class="kb-summary">
How the VMware products work together.

*Applies to: vSphere 8, NSX 4.x and VCF 5. In VCF 9, names and tools have changed*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="compute/">
  <strong>Compute</strong>
  <span>ESXi, vCenter and the tools that talk to them.</span>
</a>

<a class="kb-card" href="network/">
  <strong>Network</strong>
  <span>The way of a packet through NSX.</span>
</a>

<a class="kb-card" href="storage/">
  <strong>Storage</strong>
  <span>What happens to a write, with vSAN and replication.</span>
</a>

<a class="kb-card" href="management/">
  <strong>Management</strong>
  <span>Who manages whom, and what stops when one is down.</span>
</a>

<a class="kb-card" href="automation/">
  <strong>Automation</strong>
  <span>Aria, Tanzu and Horizon.</span>
</a>

</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
u: "Automation, monitoring,\nbackup, PowerCLI"
v: "vCenter"
n: "NSX Manager"
h: "ESXi hosts\nwith vSAN"
m: "VMs"
u -> v
u -> n
v -> h
n -> h
h -> m
```

## Three Things to Remember

- **The hosts run the VMs.** vCenter and NSX Manager only give orders. If they're down, the VMs keep running
- **vSAN and the NSX firewall are part of the host.** There's no extra VM between a VM and its disk
- **Nearly everything needs vCenter.** Backup, monitoring and automation all sign in there. So protect it first
