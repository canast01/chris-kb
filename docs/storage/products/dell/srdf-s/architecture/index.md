---
tags:
  - architecture
  - dell
description: "How SRDF/S works, how to plan it, and what its pair states can miss."
---
# SRDF/S — Architecture

<div class="kb-summary">
How SRDF/S works, how to plan it, and what its pair states can miss.

*Applies to: SRDF/S with Solutions Enabler 10.4. Check the guides for your version and setup.*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Writes, states, consistency and link failures.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Safe use of recovery and copy tools, and how Metro is different.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Test delays, and decide what happens when a link fails.</span></a>
</div>

## In one picture

```d2
direction: down

s1: "Host writes to R1" {shape: rectangle}
s2: "R2 receives and checks the data" {shape: rectangle}
s3: "The host gets its confirmation" {shape: rectangle}
s4: "Plan for link failures" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
```


## Pair States

A state doesn't show **which copy has the right data**. `Synchronized` is the normal state for
SRDF/S, but it can still include deleted or damaged data. See the [full list of
states](how-it-works.md#pair-states).

