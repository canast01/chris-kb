---
tags:
  - architecture
  - netapp
description: "SnapMirror architecture reference — replication types (async, synchronous, active sync and vault), components, connectivity requirements, and links to the DR failover steps."
---
# SnapMirror — Architecture

<div class="kb-summary">
SnapMirror architecture reference — replication types (async, synchronous, active sync and vault), components, connectivity requirements, and links to the DR failover steps.

*Applies to: SnapMirror*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Replication types, components, connectivity, CLI commands, DR failover sequence, and SVM-level replication.</span></a>
<a class="kb-card" href="policies-and-topologies/"><strong>Policies and Layouts</strong><span>What is copied and kept, fan-out, cascade and licenses.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Integration with other platforms and external systems.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Naming conventions, policy baseline, and configuration checklist.</span></a>
</div>

## In one picture

```d2
direction: down

s: "Source volume" {shape: cylinder}
t: "Destination volume\nread-only" {shape: cylinder}
a: "Destination volume\nread and write" {shape: cylinder}

s -> t: "only changed blocks"
t -> a: "snapmirror break, for DR"
```


See [How It Works](how-it-works/) for the replication types and their limits.
