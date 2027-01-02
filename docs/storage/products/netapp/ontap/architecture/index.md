---
tags:
  - architecture
  - netapp
description: "How ONTAP is built: node pairs, local tiers, volumes and storage VMs, and which NetApp system is for what."
---
# ONTAP — Architecture

<div class="kb-summary">
How ONTAP is built, and which NetApp system is for what.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Node pairs, writing data, volumes and copies.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>VMware, Active Directory, SnapCenter, Veeam and cloud.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Names, settings, free space and a final check.</span></a>
<a class="kb-card" href="ports/"><strong>Ports</strong><span>Which firewall ports it needs.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
c: "Servers\nand users"
s: "Storage VM with its\nown addresses"
v: "Volumes"
a: "Node A and its\nlocal tier"
b: "Node B and its\nlocal tier"
c -> s -> v
v -> a
v -> b
a <-> b: "takes over"
```


If one node fails, its partner takes over the disks and addresses.

## The Systems

| System | Disks | Good for |
|---|---|---|
| AFF | Only flash | Fast files and disks: databases, virtual machines |
| ASA | Only flash | Only block storage (iSCSI, FC, NVMe) |
| FAS | Flash and slow disks | Much data at a low price, backups |
| ONTAP Select | The disks of your server | Small sites. It runs as a virtual machine |
