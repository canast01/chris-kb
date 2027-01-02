---
tags:
  - vmware
  - nutanix
  - openshift
  - operations
description: "Virtualization overview: VMware, Nutanix and OpenShift, what each is for, and how the parts of VMware fit together."
---
# Virtualization

<div class="kb-summary">
VMware, Nutanix and OpenShift: choose yours, or see what each one is for.

*Applies to: VMware vSphere 8 and 9 · Nutanix AOS 7.x · OpenShift 4.x*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="vmware/"><strong>VMware Platform</strong><span>vCenter, ESXi, vSAN, NSX, VCF, VxRail, Aria Suite, Horizon, SRM, and vSphere Replication.</span></a>
<a class="kb-card" href="nutanix/"><strong>Nutanix</strong><span>AOS, AHV and Prism Central: how it works, deployment, operations, security and troubleshooting.</span></a>
<a class="kb-card" href="openshift/"><strong>OpenShift</strong><span>Red Hat OpenShift: installation, networking, operators, security and troubleshooting.</span></a>
</div>

## What each one is for

- **VMware vSphere:** runs virtual machines. You manage it with vCenter.
- **VxRail:** Dell servers that come with VMware and vSAN, and are updated as one.
- **Nutanix:** virtual machines and storage on the same servers. You manage it with Prism.
- **OpenShift:** runs containers, based on Kubernetes. It can run on VMware, on servers or in the cloud.

## How VMware fits together

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "VCF: installs and\nupdates everything"
b: "vCenter: manages\nhosts and VMs"
c: "NSX: networks\nand firewall"
e: "ESXi hosts:\nrun the VMs"
f: "vSAN: storage from\nthe hosts' disks" {shape: cylinder}
a -> b
a -> c
b -> e
c -> e
e -> f
```

You can use vSphere without VCF, NSX and vSAN. Then the storage is an array, and the network is a normal one.
