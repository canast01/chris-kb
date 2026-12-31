---
tags:
  - dell
  - unity
  - architecture
description: "Unity XT architecture: two storage processors, mirrored cache, pools, and the real maximum capacity of each model."
---
# Unity — Architecture

<div class="kb-summary">
Two processors share the work. If one fails, the other takes over its LUNs and file systems.

*Applies to: Unity XT*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Processors, cache, pools and snapshots.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>VMware, replication and hosts.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Pools, RAID, balance and snapshots.</span>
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
h: "Hosts and users"
a: "Processor A"
b: "Processor B"
p: "Pools on shared drives" {shape: cylinder}
h -> a
h -> b
a <-> b: "copy of new writes"
a -> p
b -> p
```

Each LUN belongs to one processor. Give every host paths to **both**, or a failure cuts it off.

## Models

| Model | Most drives | Most raw capacity |
|---|---|---|
| 380 and 380F | 500 | 2.4 PB |
| 480 and 480F | 750 | 4 PB |
| 680 and 680F | 1000 | 8 PB |
| 880 and 880F | 1500 | 16 PB |

- **F** means all-flash. Without it, flash and hard disks can be mixed
- The real maximum depends on the drive sizes that you can buy
- **UnityVSA** is the same software as a VM

!!! warning "End of sale"
    Read the note on the [Unity page](../index.md) before you plan a new one.

Source: [Dell's overview of the Unity XT family](https://infohub.delltechnologies.com/en-au/l/dell-validated-solution-for-sap-hana-tdi-deployments-with-dell-unity-xt-storage-1/unity-xt-family-overview-1).
