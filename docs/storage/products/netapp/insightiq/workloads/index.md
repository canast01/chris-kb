---
description: "Dell InsightIQ workloads: choosing Simple or Scale by the number of PowerScale clusters and nodes, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - dell
---
# Dell InsightIQ — Workloads

<div class="kb-summary">
Matching Dell InsightIQ to the PowerScale estate it monitors: Simple for up to 10 clusters or 252 nodes, Scale for up to 20 clusters or 504 nodes, and more instances beyond that, from Dell's 6.4.0 installation guide.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Sizing to the Estate

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_e: "PowerScale estate"
n_s: "Size" {shape: diamond}
n_a: "Simple"
n_b: "Scale"
n_c: "More instances"
n_e -> n_s
n_s -> n_a
n_s -> n_b
n_s -> n_c
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system.

| Estate | Use |
|---|---|
| Up to 10 clusters or 252 nodes | InsightIQ Simple, or Scale with 8 vCPUs and 16 GB |
| Up to 20 clusters or 504 nodes | InsightIQ Scale with 12 vCPUs and 32 GB |
| More | Additional InsightIQ instances |

Add each cluster to only one InsightIQ at a time.

## Per-Client and Protocol Views

Breaking down workloads by client or protocol is described in Dell's **InsightIQ Administration Guide**, which we
haven't reviewed. Earlier versions of this page described views we couldn't check.
