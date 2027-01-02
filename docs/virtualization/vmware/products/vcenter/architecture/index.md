---
tags:
  - architecture
  - vcenter
  - vmware
  - vsphere-8
description: "How vCenter is built, what depends on it, and what still works when it is down."
---
# vCenter Server — Architecture

<div class="kb-summary">
How vCenter is built, and what still works when it's down.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="how-it-works/"><strong>How It Works</strong><span>Its services, sizes and logs.</span></a>
<a class="kb-card" href="integrations/"><strong>Integrations</strong><span>Sign-in, monitoring, logs and NSX.</span></a>
<a class="kb-card" href="design-standards/"><strong>Design Standards</strong><span>Names, cluster settings and machines.</span></a>
<a class="kb-card" href="ports/"><strong>Ports</strong><span>Which firewall ports it needs.</span></a>
</div>

## In one picture

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
c: "vSphere Client"
v: "vpxd: the\nmain service"
d: "Database"
h: "Agent on each\nESXi host"
c -> v
v -> d: "stores"
v -> h: "commands"
```


## If vCenter Is Down

| Still works | Doesn't work |
|---|---|
| All virtual machines | Moving machines (vMotion) |
| Restart after a host fails (HA) | Balancing the load (DRS) |
| Managing one host directly | Most backups, new machines from templates |

So a broken vCenter is urgent, but no reason to panic. See [vCenter outage](../../../operations/runbooks/vcenter-outage.md).
