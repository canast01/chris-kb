---
tags:
  - architecture
  - san
description: "How Nexus Dashboard fits together: nodes, two networks, and why storage traffic does not depend on it."
---
# Nexus Dashboard — Architecture

<div class="kb-summary">
The parts of Nexus Dashboard, and how they work together.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>


<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>What it does, and what happens when it stops.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Mail, syslog, Splunk, CyberArk and vCenter.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Sizes, limits, delay and names.</span></a>
<a class="kb-card" href="ports/"><strong>Ports</strong><span>What to open in the firewall.</span></a>
</div>

## How the Parts Fit Together

```d2
direction: right
u: "You"
n: "Nexus\nDashboard"
a: "Fabric A\nswitches"
b: "Fabric B\nswitches"
h: "Hosts and\nstorage"
u -> n
n -> a: "manages"
n -> b: "manages"
a <-> h: "data"
b <-> h: "data"
```

**Storage traffic never goes through Nexus Dashboard.** If it stops, hosts keep their storage.

| Part | What it does |
|---|---|
| Primary nodes | Run the cluster. One or three |
| Secondary nodes | Add capacity. Only when you first install it |
| Standby nodes | Wait to replace a failed primary node |
| Management network | Web interface, SSH, sign-in, time |
| Data network | Traffic between nodes, and telemetry |

From 4.1.1, Fabric Controller (NDFC), Insights (NDI) and Orchestrator (NDO) are parts of one product.

## See also

- [How It Works](how-it-works.md)
- [Deploy](../deploy/index.md)
- [Hardening](../security/hardening.md)
