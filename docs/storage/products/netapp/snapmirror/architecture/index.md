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


```d2
direction: right

SRC: "Source Volume\nSVM / Cluster A" {shape: rectangle}
DST: "Destination Volume\nSVM / Cluster B — read-only" {shape: rectangle}
SNAP: "Local Snapshots" {shape: rectangle}
DRACT: "DR Active Volume\n(after SnapMirror break" {shape: rectangle}

SRC -> DST
SRC -> SNAP
DST -> DRACT
```

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Replication types, components, connectivity, CLI commands, DR failover sequence, and SVM-level replication.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Integration with other platforms and external systems.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Naming conventions, policy baseline, and configuration checklist.</span></a>
</div>

See [How It Works](how-it-works/) for the replication types and their limits.
