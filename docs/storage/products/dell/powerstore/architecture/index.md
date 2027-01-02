---
tags:
  - architecture
  - dell
description: "How PowerStore works, how to design it safely, and what to check before you connect it to other systems."
---
# PowerStore — Architecture

<div class="kb-summary">
How PowerStore works, how to design it safely, and what to check before you connect it to other systems.

*Applies to: PowerStore T, Q and X models. Features depend on the model and version.*
</div>

<div class="kb-grid kb-grid-3">
  <a class="kb-card" href="how-it-works/">
    <div class="kb-card-icon">⚙️</div>
    <div class="kb-card-title">How It Works</div>
    <div class="kb-card-desc">Nodes, appliances, copies and Metro, and what they can't protect you from.</div>
  </a>
  <a class="kb-card" href="integrations/">
    <div class="kb-card-icon">🔗</div>
    <div class="kb-card-title">Integrations</div>
    <div class="kb-card-desc">How to connect VMware, backup, monitoring and automation tools safely.</div>
  </a>
  <a class="kb-card" href="design-standards/">
    <div class="kb-card-icon">📐</div>
    <div class="kb-card-title">Design Standards</div>
    <div class="kb-card-desc">Choose supported versions, and plan for failures, growth and recovery.</div>
  </a>
</div>

## In one picture

```d2
direction: down

s1: "Hosts" {shape: rectangle}
s2: "Two nodes in each appliance" {shape: rectangle}
s3: "PowerStore storage" {shape: rectangle}
s4: "Snapshots and replication" {shape: rectangle}
s5: "A separate, tested backup" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```


## Models

| Models | What to know |
|---|---|
| **T** | Use the [T and Q upgrade paths](../operations/install-upgrade.md#t-and-q-models) |
| **Q** | Need PowerStoreOS **4.0 or later** |
| **X** | **Don't support PowerStoreOS 3.5 or later**. Use the [X upgrade paths](../operations/install-upgrade.md#x-models) |

For **newer models**, use the Info Hub. Don't assume that models with similar names have the
same features or limits. **Don't use the 500X model from old pages.** It isn't in the
matrix.
