---
tags:
  - architecture
  - esxi
  - vmware
  - vsphere-8
description: "How ESXi is built, and which kinds of cluster you can make with it."
---
# ESXi — Architecture

<div class="kb-summary">
How ESXi is built, and which kinds of cluster you can make.

*Applies to: ESX 9.x (VCF 9) · ESXi 8.0 U3 (vSphere 8, EoGS 2027-10-11)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>How it shares processor and memory, and how it starts.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Storage, switches, backup, logs and monitoring.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Start disk, time, storage paths and cluster size.</span></a>
<a class="kb-card" href="ports/"><strong>Ports</strong><span>Which firewall ports it needs.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Host fails"
b: "vSphere HA\nnotices it"
c: "Its machines start\non other hosts"
a -> b -> c
```


The machines are off for a few minutes, because they start again. This needs a cluster and storage that all hosts can reach.

## Kinds of Cluster

| Kind | Hosts at least | Storage | Machines restart by themselves |
|---|---|---|---|
| One host alone | 1 | Its own disks | No |
| Cluster with shared storage | 2. Better 3, for updates | SAN or NAS | Yes |
| vSAN cluster | 3, or 2 with a witness | The disks in the hosts | Yes |
| Stretched vSAN cluster | 2 for each site, and a witness | Copies at both sites | Yes, also at the other site |
