---
tags:
  - vxrail
description: "VxRail hardware: node health, disk replacement, network cards, power, iDRAC and firmware versions, and what to check before you pull a disk."
---
# VxRail Hardware

<div class="kb-summary">
Check and replace hardware in VxRail nodes.

*Applies to: Dell VxRail 8.0*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="node-health/">
  <strong>Node Health</strong>
  <span>See the state of each node.</span>
</a>

<a class="kb-card" href="disk-replacement/">
  <strong>Disk Replacement</strong>
  <span>One disk at a time, with SolVe.</span>
</a>

<a class="kb-card" href="nic-health/">
  <strong>Network Cards</strong>
  <span>Links, state and distributed switch.</span>
</a>

<a class="kb-card" href="power-cooling/">
  <strong>Power and Cooling</strong>
  <span>Power supplies, fans and events.</span>
</a>

<a class="kb-card" href="idrac/">
  <strong>iDRAC</strong>
  <span>Users, passwords and logs.</span>
</a>

<a class="kb-card" href="firmware-inventory/">
  <strong>Firmware Versions</strong>
  <span>Which version runs where?</span>
</a>

</div>

## Before you replace a part

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Dell confirms\nthe broken part"
b: "Is vSAN healthy,\nno resync?"
w: "Wait"
c: "Get the steps\nfrom Dell SolVe"
d: "Replace ONE part"
e: "Check again"
a -> b
b -> w: "no"
b -> c: "yes"
c -> d -> e
```

!!! danger "Don't pull a second disk"
    While vSAN repairs itself, a second missing disk or node can mean **lost data**.
