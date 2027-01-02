---
tags:
  - architecture
  - vmware
  - vsan
  - vsphere-8
description: "How vSAN is built: the two designs (OSA and ESA), storage policies, and what happens when a host fails."
---
# vSAN — Architecture

<div class="kb-summary">
How vSAN is built, and what happens when a host fails.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>The two designs, and how data is written.</span></a>
<a class="kb-card" href="component-states/"><strong>Component States</strong><span>What "absent" and "degraded" mean.</span></a>
<a class="kb-card" href="resync-mechanics/"><strong>Resync</strong><span>When vSAN copies data again, and how much space it needs.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>vCenter, witness, file shares and monitoring.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Hosts, policies, names and free space.</span></a>
<a class="kb-card" href="ports/"><strong>Ports</strong><span>Which firewall ports it needs.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "A host fails"
b: "Its data is\nabsent"
c: "Back within\n60 minutes?"
d: "Copies only\nwhat changed"
e: "Makes new copies\non other hosts"
a -> b -> c
c -> d: "yes"
c -> e: "no"
```


With the usual policy, a copy is on another host. So nothing is lost, and the machines that ran there start again elsewhere.

## Two Designs

| | OSA (the older one) | ESA |
|---|---|---|
| Disks | A fast cache disk and slower ones, in groups | Only NVMe, all equal |
| Hosts at least | 3, or 2 with a witness. Better 4 | The same |
| Choose it for | Hardware that isn't approved for ESA | New clusters |

You can't switch a cluster from one to the other by a click. See [Install & Upgrade](../operations/install-upgrade.md).

## Storage Policies

A policy says how many failures a machine survives. It's set for each machine.

| Policy | Hosts at least | Space for 100 GB |
|---|---|---|
| 1 failure, mirror | 3 | 200 GB |
| 1 failure, RAID-5 | 4. With ESA 3 | 133 GB. With ESA 125 or 150 GB |
| 2 failures, RAID-6 | 6 | 150 GB |

Plan one host more, so that vSAN can repair itself.
