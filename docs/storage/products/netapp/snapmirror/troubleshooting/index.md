---
tags:
  - netapp
  - troubleshooting
search:
  boost: 1.5
description: "SnapMirror troubleshooting: first checks, the right page for each problem, and what you must not do."
---
# NetApp SnapMirror — Troubleshooting

<div class="kb-summary">
First checks, then the right page for your problem.

*Applies to: SnapMirror in ONTAP 9*
</div>

<div class="kb-grid kb-grid-2">

<a class="kb-card" href="common-issues/">
  <strong>Common Issues</strong>
  <span>What to check, without losing data.</span>
</a>

<a class="kb-card" href="diagnostics/">
  <strong>Diagnostics</strong>
  <span>Checks that only read.</span>
</a>

<a class="kb-card" href="escalation/">
  <strong>Escalation</strong>
  <span>What to collect for NetApp.</span>
</a>

<a class="kb-card" href="known-issues/">
  <strong>Known Issues</strong>
  <span>Bugs, and common errors.</span>
</a>

</div>

## Start here

Run this on the **destination** cluster. It only reads:

```bash
snapmirror show -fields state,status,healthy,lag-time,unhealthy-reason
```

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "Healthy?"
l: "yes: is the delay\nlonger than planned?"
r: "no: read\nunhealthy-reason"
s: "Schedule, bandwidth\nor a big change"
n: "Network, space or\nmissing snapshot"
q -> l -> s
q -> r -> n
```

!!! danger "Don't delete the relationship to fix it"
    You can lose the common snapshot. Then all data must be copied again. **Don't delete snapshots with `snapmirror` in the name** for the same reason.
