---
tags:
  - architecture
  - vmware
  - vsphere-replication
description: "How replication data moves, and how to plan networks, limits, storage and recovery."
---
# vSphere Replication — Architecture

<div class="kb-summary">
How replication data moves, and how to plan networks, limits, storage and recovery.

*Applies to: vSphere Replication 9.0.x*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Architecture overview, topology, and how it fits in the stack.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Integration with other platforms and services.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Naming conventions, design rules, and configuration baselines.</span></a>
</div>

## In one picture

```d2
direction: down

source_vm: "Source VM" {shape: rectangle}
legacy_or_enhanced: "Legacy or Enhanced" {shape: rectangle}
target_storage: "Target storage" {shape: rectangle}
recovery_plan: "Recovery plan" {shape: rectangle}

source_vm -> legacy_or_enhanced
legacy_or_enhanced -> target_storage
target_storage -> recovery_plan
```

