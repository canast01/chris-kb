---
tags:
  - architecture
  - dell
description: "How RecoverPoint copies each write to a journal, and why that lets you go back to an earlier moment."
---
# RecoverPoint — How It Works

<div class="kb-summary">
How RecoverPoint copies each write to a journal, and why that lets you go back to an earlier moment.

*Applies to: RecoverPoint 5.x*
</div>
![RecoverPoint — How It Works](../../../../../assets/storage-dell-recoverpoint-architecture-how-it-works.svg)

```d2
direction: down
h: "Server"
s: "Splitter"
p: "Production disk" {shape: cylinder}
r: "RPA: site A"
t: "RPA: site B"
j: "Journal" {shape: cylinder}
c: "Copy disk" {shape: cylinder}
h -> s: "1. Write"
s -> p: "2. Write"
s -> r: "2. Same write"
r -> t: "3. Send"
t -> j: "4. Save in order"
j -> c: "5. Update the copy"
```

## Overview

Dell EMC RecoverPoint provides continuous data protection (CDP) and continuous remote replication (CRR) through journal-based replication. RPA (RecoverPoint Appliance) clusters at each site intercept writes via splitters and maintain a rolling journal enabling point-in-time recovery to any point within the journal window. All volumes that must be recovered together are grouped into a Consistency Group (CG).

## Topology

```d2
direction: down

h: "Production hosts" {shape: rectangle}
a: "Storage at site A\nproduction volumes" {shape: cylinder}
r: "RPA cluster\nsite A" {shape: rectangle}
t: "RPA cluster\nsite B" {shape: rectangle}
b: "Storage at site B\njournal and copy" {shape: cylinder}

h -> a: "writes"
h -> r: "splitter sends a copy"
r -> t: "WAN, compressed"
t -> b: "journal first, then copy"
```

## The journal

The journal holds many earlier moments of the data. **It's meant to be full.** When it is, RecoverPoint removes the oldest moment to make room for the newest. Replication carries on.

- **Bigger journal:** you can go back further
- **More writes:** you can go back **less** far with the same journal
- **High load:** new data arrives faster than the journal can take it. RecoverPoint tries again, and may then pause and wait for you

To work out the size, see [Standards](design-standards.md#journal-size). There's no single size that fits every system.

## High Availability

- RPA clusters operate active-active within a site; an RPA failure causes automatic redistribution of CGs to surviving RPAs
- The repository volume holds the settings, and helps the RPAs choose a leader. If the cluster can't agree, call Dell Support
- Minimum 2 RPAs per cluster for HA; 4+ for large environments

---

## See also

- [Recoverpoint — Design Standards](design-standards.md)
- [Recoverpoint — Integrations](integrations.md)
- [Recoverpoint — Deploy](../deploy/index.md)
