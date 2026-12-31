---
tags:
  - dell
  - recoverpoint
  - architecture
description: "RecoverPoint architecture: splitter, appliances and journal, and the difference between local, remote and both."
---
# RecoverPoint — Architecture

<div class="kb-summary">
Every write is copied, and kept in a journal so that you can go back in time.

*Applies to: RecoverPoint 5.x*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Splitter, appliances and journal.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>PowerMax, Unity, VPLEX and VMware.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Groups, journal size and networks.</span>
</a>

<a class="kb-card" href="ports/">
  <strong>Ports</strong>
  <span>Which ports to open, and between what.</span>
</a>

</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
h: "Server writes"
s: "Splitter\n(in the array)"
a: "Your storage" {shape: cylinder}
r: "RecoverPoint\nappliances"
j: "Journal" {shape: cylinder}
c: "Copy" {shape: cylinder}
h -> s
s -> a
s -> r
r -> j
j -> c: "later"
```

## Where the copy is

| Name | Copy | Protects against |
|---|---|---|
| Local (CDP) | On the same site | Deleted or damaged data. **Not** the loss of the site |
| Remote (CRR) | On another site | Loss of the site too |
| Both (CLR) | On both | Both |

- **Going back** works for as long as the journal reaches. A busy system fills it faster
- A **remote copy** can be a little behind when it's asynchronous. How far depends on the line between the sites
