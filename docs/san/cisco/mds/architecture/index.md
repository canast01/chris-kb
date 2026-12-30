---
tags:
  - architecture
  - san
description: "The parts of a Cisco MDS storage network: two fabrics, VSANs, zones, links between switches, fabric switches and directors."
---
# Cisco MDS — Architecture

<div class="kb-summary">
The parts of a Cisco MDS storage network, and how they work together.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>


<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>From the cable to the disk: logins, VSANs and zones.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Nexus Dashboard, time, logs, monitoring and NPIV.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Rules, names, models, limits and long distances.</span></a>
<a class="kb-card" href="ports/"><strong>Ports</strong><span>What to open in the firewall.</span></a>
</div>

## How the Parts Fit Together

```d2
direction: right
h: "Host"
p1: "Switch A1"
p2: "Switch A2"
s: "Storage"
h <-> p1: "login,\nVSAN 10"
p1 <-> p2: "port channel"
p2 <-> s: "login,\nVSAN 10"
```

This is **fabric A**. Fabric B looks the same, and shares nothing with it.

| Part | What it does |
|---|---|
| Fabric | A group of connected switches. You need two |
| VSAN | Splits a switch into separate virtual fabrics |
| Zone | Says which devices may talk to each other |
| Port channel | Several cables that work as one link |
| Domain ID | The number of a switch in a VSAN |

Fabric switches have a fixed number of ports. **Directors** have modules, and two supervisors, so that one can fail. See [Models](design-standards.md#models).

## See also

- [How It Works](how-it-works.md)
- [Deploy](../deploy/index.md)
- [Procedures](../operations/procedures.md)
