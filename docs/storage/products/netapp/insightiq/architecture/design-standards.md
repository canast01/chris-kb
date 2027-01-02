---
tags:
  - architecture
  - dell
description: "Plan Dell InsightIQ 6.4: Simple or Scale, size of the server and the datastore, network, and checklists before and after the installation."
---
# Dell InsightIQ — Design Standards

<div class="kb-summary">
Choose the right kind and size, and check everything before you hand it over.

*Applies to: Dell PowerScale InsightIQ 6.4*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "How many clusters\nand nodes?" {shape: diamond}
s: "Simple"
l: "Scale"
m: "More than one\nInsightIQ"
a -> s: "up to 10\nor 252"
a -> l: "up to 20\nor 504"
a -> m: "more"
```
## Simple or Scale

**Simple:**

- Up to 10 clusters or 252 nodes
- A ready-made VM for ESXi 8.0 U3 or 9.0, or Workstation 17
- 8 vCPUs, 16 GB memory
- Datastore: a 1.5 TB disk in the VM, or NFS. Thin is recommended

**Scale:**

- Up to 20 clusters or 504 nodes
- You install it on RHEL 8.10, 9.6 or 10.0, Ubuntu 24.04 LTS, or SUSE 15 SP6 (English only)
- Up to 10 clusters or 252 nodes: 8 vCPUs, 16 GB memory, 500 GB disk
- More: 12 vCPUs, 32 GB memory, 1 TB disk
- Datastore: local or NFS

Dell's sizes for the datastore are for **six months** of history.

## Network

- One fixed IP address. It's also the address of the website
- It must reach each cluster
- Open the [ports](ports.md)

## Before You Install

- [ ] Each cluster has a supported OneFS version, **without** FIPS or STIG hardening
- [ ] The password of the user `insightiq` is set on each cluster
- [ ] The datastore is big enough for your nodes
- [ ] Ports are open, and port 5001 is free on the server
- [ ] The administrator password follows Dell's rules

## Before You Hand It Over

- [ ] Each cluster is connected, and new data arrives
- [ ] People sign in with their own account
- [ ] Alert e-mails reach the team
- [ ] You wrote down the free space, and how fast it shrinks

**Upgrade to 6.4:** only from the versions that Dell lists, and with 40 GB free.

Source: Dell *PowerScale InsightIQ 6.4.0 Installation Guide* (November 2026). Nothing was run on a real system.

## See also

- [How It Works](how-it-works.md)
- [Integrations](integrations.md)
- [Deploy](../deploy/index.md)
