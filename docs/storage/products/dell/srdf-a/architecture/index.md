---
tags:
  - architecture
  - dell
description: "How SRDF/A works, how to plan it, and what its pair states can miss."
---
# SRDF/A — Architecture

<div class="kb-summary">
How SRDF/A works, how to plan it, and what its pair states can miss.

*Applies to: SRDF/A with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Cycles, consistency, DSE and resync risks.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Safe use of recovery, copy and monitoring tools.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Planning for busy times, outages and recovery.</span></a>
</div>

## In one picture

```d2
direction: down

s1: "Host writes to R1" {shape: rectangle}
s2: "SRDF/A groups writes into cycles" {shape: rectangle}
s3: "Cycles are sent to R2" {shape: rectangle}
s4: "Protect R2 before a resync" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
```


## Pair States

A state doesn't show **which copy has the right data**. `Consistent` can miss changes that R1
still needs from R2. `Suspended` isn't always planned, and `Failed Over` **doesn't prove that
R1 is blocked**. Use the [health checks](../operations/health-checks.md) on both sides.

