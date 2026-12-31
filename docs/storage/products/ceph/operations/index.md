---
tags:
  - ceph
  - operations
description: "Ceph operations: daily health check, disks and servers, upgrades, backup, commands and scripts, and what to do before maintenance."
---
# Ceph — Operations

<div class="kb-summary">
Daily work on a Ceph cluster.

*Applies to: Ceph Squid (19.2), Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="health-checks/">
  <strong>Health Checks</strong>
  <span>The daily check, and what the warnings mean.</span>
</a>

<a class="kb-card" href="procedures/">
  <strong>Procedures</strong>
  <span>Add, replace and remove disks. Maintenance.</span>
</a>

<a class="kb-card" href="install-upgrade/">
  <strong>Upgrades</strong>
  <span>Which versions get updates, and how to upgrade.</span>
</a>

<a class="kb-card" href="backup-restore/">
  <strong>Backup & Restore</strong>
  <span>Copies of disks, files, objects and settings.</span>
</a>

<a class="kb-card" href="cli-reference/">
  <strong>CLI Reference</strong>
  <span>The commands you use most.</span>
</a>

<a class="kb-card" href="scripts/">
  <strong>Scripts</strong>
  <span>Health check, capacity report, disk replacement.</span>
</a>

<a class="kb-card" href="faq/">
  <strong>FAQ</strong>
  <span>Short answers.</span>
</a>

</div>

## Before you restart a server

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Cluster is\nHEALTH_OK?"
s: "Stop. Fix it first"
n: "Set noout"
w: "Do the work on\nONE server"
c: "All PGs\nactive+clean?"
u: "Remove noout"
a -> s: "no"
a -> n: "yes"
n -> w -> c
c -> u: "yes"
```

`noout` tells Ceph not to move data while the server is away. **Don't forget to remove it:** while it is set, Ceph doesn't replace the copies of a failed disk.

The full steps are in [Procedures](procedures/index.md).
