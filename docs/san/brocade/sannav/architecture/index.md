---
tags:
  - brocade
  - san
  - sannav
  - architecture
description: "SANnav architecture: Management Portal and Global View, server sizes for version 3.0.1, and limits by switch ports."
---
# SANnav — Architecture

<div class="kb-summary">
The Management Portal looks after the switches. Global View puts several portals together.

*Applies to: Brocade SANnav Management Portal and Global View*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Discovery, data and alerts.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Switches, vCenter, directory and logs.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Size, place and backup.</span>
</a>

<a class="kb-card" href="ports/">
  <strong>Ports</strong>
  <span>Which ports to open, and between what.</span>
</a>

</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
u: "Your browser"
g: "Global View\n(optional)"
p1: "Management Portal\nsite 1"
p2: "Management Portal\nsite 2"
s1: "Switches"
s2: "Switches"
u -> g
g -> p1 -> s1
g -> p2 -> s2
```

## Size of the Management Portal, version 3.0.1

| Size | Switch **ports** | vCPU | Memory | Disk |
|---|---|---|---|---|
| Small | 600 (Base license) or 3,000 (Enterprise) | 16 | 48 GB | 600 GB |
| Large | 15,000 (Enterprise) | 24 | 96 GB | 1.2 TB |

- **Ports count, and not switches.** Our old table was wrong about this
- As a ready-made VM (OVA), Broadcom requires ESX 9. On your own server, it needs Red Hat Enterprise Linux 9.7
- Give the VM a **fixed MAC address**. If it changes, the license stops being valid
- Other versions need other sizes, so read the release notes of yours

## Global View

One Global View can hold up to **20** Management Portals. It doesn't work without at least one.

Sources: [SANnav 3.0.1 release notes](https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes), [SANnav FAQ](https://docs.broadcom.com/doc/SANnav-FAQ).
