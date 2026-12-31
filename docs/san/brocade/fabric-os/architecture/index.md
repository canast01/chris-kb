---
tags:
  - brocade
  - san
  - fabric-os
  - architecture
description: "Fabric OS architecture: two separate fabrics, zoning, links between switches, ports and design standards."
---
# Brocade Fabric OS — Architecture

<div class="kb-summary">
Every server has a path through each of two separate fabrics. If one fabric fails, the other carries on.

*Applies to: Brocade Fabric OS 9.x and 10.x*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Login, name server, zoning and links.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>SANnav, vCenter and storage arrays.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Names, zoning, links and security.</span>
</a>

<a class="kb-card" href="ports/">
  <strong>Ports</strong>
  <span>Which ports to open for management.</span>
</a>

</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
h: "Server with two ports"
a: "Fabric A"
b: "Fabric B"
s: "Storage, both controllers" {shape: cylinder}
h -> a -> s
h -> b -> s
```

**Never connect fabric A with fabric B.** One mistake would then reach both.

The models and port numbers are on the [Fabric OS page](../index.md#models).
