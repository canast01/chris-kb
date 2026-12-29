---
tags:
  - architecture
  - dell
description: "Host-side multipath I/O driver for Dell/EMC arrays. Intercepts block I/O and distributes it across all available HBA paths with ALUA-aware load balancing..."
---
# PowerPath — Architecture

<div class="kb-summary">
Host-side multipath I/O driver for Dell/EMC arrays. Intercepts block I/O and distributes it across all available HBA paths with load balancing (each array class has its own default policy) and automatic sub-millisecond failover on path loss.

*Applies to: PowerPath*
</div>

![PowerPath — Architecture — Diagram](../../../../../assets/storage-dell-powerpath-architecture-diagram.svg)

```d2
direction: down
h: "Host: the app sees ONE disk"
p: "PowerPath: picks a path"
p1: "HBA 0, fabric A, SP-A"
p2: "HBA 0, fabric A, SP-B"
p3: "HBA 1, fabric B, SP-A"
p4: "HBA 1, fabric B, SP-B"
a: "Storage array" {shape: cylinder}
h -> p
p -> p1 -> a
p -> p2 -> a
p -> p3 -> a
p -> p4 -> a
```
![PowerPath Architecture](../../../../../assets/powerpath-architecture-overview.svg)

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>How it works, integrations, and design standards.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Integration with PowerMax, Unity, and host OS multipath frameworks.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Path count requirements, load-balancing policy standards, and installation best practices.</span></a>
</div>

## Load-Balancing Policies

| Policy | Code | Description |
|---|---|---|
| CLAROpt | `co` | CLARiiON optimization: default for Unity, VNX and CLARiiON only |
| RoundRobin | `rr` | Even distribution across all paths regardless of ALUA state |
| BasicFailover | `bf` | Single active path; failover only — no load balancing |

## Host-Side MPIO Stack

