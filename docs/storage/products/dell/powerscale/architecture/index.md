---
tags:
  - dell
  - powerscale
  - architecture
description: "PowerScale architecture: how OneFS spreads files over nodes, node families, cluster size and network."
---
# PowerScale — Architecture

<div class="kb-summary">
Every node holds a part of every big file. More nodes give more space and more speed.

*Applies to: PowerScale (Isilon), OneFS 9.x*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>OneFS, protection, SmartConnect and SyncIQ.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Active Directory, VMware, S3 and Hadoop.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Zones, names, protection and replication.</span>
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
u: "Users and servers\nNFS, SMB, S3, HDFS"
s: "SmartConnect:\none name for all nodes"
n1: "Node 1"
n2: "Node 2"
n3: "Node 3 and more"
f: "One file system: /ifs" {shape: cylinder}
u -> s
s -> n1 -> f
s -> n2 -> f
s -> n3 -> f
```

## Size

A cluster has **3 to 252 nodes**. You can mix node families in one cluster, but each family needs its own minimum number of nodes.

## Node families

| Family | Examples | Drives | Good for |
|---|---|---|---|
| F | F210, F710, F910 (older: F200, F600, F900) | All flash | Fast work: AI, video, chip design |
| H | H700, H7000 | Hard disks, with flash as a cache | Home folders and general files |
| A | A300, A3000 | Hard disks, with flash as a cache | Archives and data that's rarely read |

H and A nodes come **four in one chassis**.

Sources: [OneFS technical overview](https://www.dell.com/en-us/infohub/articles/dell-powerscale-onefs-technical-overview),
[large clusters](https://www.dell.com/en-us/infohub/articles/dell-powerscale-considerations-and-best-practices-for-large-clusters).
