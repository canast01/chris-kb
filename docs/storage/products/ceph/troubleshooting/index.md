---
tags:
  - ceph
  - troubleshooting
search:
  boost: 1.5
description: "Ceph troubleshooting: read the health state, find the right page for a warning, and know what you must not do."
---
# Ceph — Troubleshooting

<div class="kb-summary">
Read the state of the cluster, then go to the right page.

*Applies to: Ceph Squid (19.2), Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

<div class="kb-grid kb-grid-2">

<a class="kb-card" href="common-issues/">
  <strong>Common Issues</strong>
  <span>Disk down or full, slow cluster, clocks, monitors.</span>
</a>

<a class="kb-card" href="diagnostics/">
  <strong>Diagnostics</strong>
  <span>Logs, crashes, network tests, support package.</span>
</a>

<a class="kb-card" href="escalation/">
  <strong>Escalation</strong>
  <span>When and how to open a support case.</span>
</a>

<a class="kb-card" href="known-issues/">
  <strong>Known Issues</strong>
  <span>Real bugs, and the version that fixes them.</span>
</a>

</div>

## Start here

```bash
ceph -s
ceph health detail
```

Both commands only read. They change nothing.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
h: "ceph health detail"
o: "HEALTH_OK:\nlook at the app\nor the network"
w: "HEALTH_WARN:\ndata is there,\nfix it today"
e: "HEALTH_ERR:\nact now"
c: "Common Issues"
x: "Escalation"
h -> o
h -> w -> c
h -> e -> c
e -> x: "PGs inactive\nor cluster full"
```

| You see | Go to |
|---|---|
| `OSD_DOWN` | [An OSD is down](common-issues/index.md#an-osd-is-down) |
| `OSD_NEARFULL`, `OSD_FULL`, writing is blocked | [An OSD is full](common-issues/index.md#an-osd-is-full) |
| `SLOW_OPS`, apps are slow | [The cluster is slow](common-issues/index.md#the-cluster-is-slow) |
| `PG_DEGRADED`, `PG_AVAILABILITY` | [PGs aren't active+clean](common-issues/index.md) |
| `MON_CLOCK_SKEW` | [Clocks differ](common-issues/index.md#clocks-differ) |
| `ceph -s` gives no answer | [Most monitors are down](common-issues/index.md#most-monitors-are-down) |

!!! danger "Don't do this"
    - Don't restart several servers at once.
    - Don't remove a disk from the cluster while PGs are not `active+clean`.
    - Don't mark data as *lost* without the support team. It can't be undone.
