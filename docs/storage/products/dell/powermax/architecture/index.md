---
tags:
  - dell
  - powermax
  - architecture
description: "PowerMax architecture: node pairs, shared cache, capacity of the 2500 and 8500, and replication."
---
# PowerMax — Architecture

<div class="kb-summary">
Many nodes that work together as one array. If one fails, the others go on.

*Applies to: PowerMax 2500 and 8500*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Nodes, cache, SRDF and snapshots.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>VMware, databases, backup and scripts.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Replication, zoning and host connections.</span>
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
h: "Hosts"
n1: "Node 1"
n2: "Node 2"
c: "Shared cache\n(two copies of new writes)"
d: "Flash drives" {shape: cylinder}
r: "PowerMax at\nanother site"
h -> n1
h -> n2
n1 -> c
n2 -> c
c -> d: "later"
c -> r: "SRDF"
```

A write is safe as soon as two copies are in the cache. **That's why it's fast:** the drives come later.

## Models

| | PowerMax 2500 | PowerMax 8500 |
|---|---|---|
| Node pairs | 1 to 2 | 1 to 8 |
| Drives | Up to 96 | Up to 384 |
| Biggest *effective* capacity | 8 PBe | 18 PBe. A newer Dell page says 20 PBe, from PowerMaxOS 10.4 |

**PBe is an effective number.** It assumes that your data gets smaller through compression and deduplication. Ask for the *usable* capacity, and for the data reduction that Dell promises for **your** data.

Source: [Dell's data sheet for the 2500 and 8500](https://www.delltechnologies.com/asset/en-us/products/storage/technical-support/powermax-2500-8500-spec-sheet.pdf).
