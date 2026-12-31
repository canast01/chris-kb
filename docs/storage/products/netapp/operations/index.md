---
tags:
  - netapp
  - operations
description: "NetApp operations: alerts by mail and SNMP, daily and weekly health checks for ONTAP clusters, and how to open a support case."
---
# NetApp Operations

<div class="kb-summary">
Daily work for all your ONTAP clusters.

*Applies to: ONTAP 9*
</div>

<div class="kb-grid kb-grid-2">

<a class="kb-card" href="health-checks/">
  <strong>Health Checks</strong>
  <span>Daily, weekly and before a change.</span>
</a>

<a class="kb-card" href="alerts/">
  <strong>Alerts</strong>
  <span>Mail, syslog and SNMP, and what to do first.</span>
</a>

<a class="kb-card" href="support-cases/">
  <strong>Support Cases</strong>
  <span>Phone numbers, priorities and what to send.</span>
</a>

<a class="kb-card" href="faq/">
  <strong>FAQ</strong>
  <span>Short answers.</span>
</a>

</div>

## A normal day

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
c: "Health check"
o: "All good:\nnothing to do"
a: "Alert or bad result:\nread the Alerts page"
s: "Data can't be reached,\nor a controller is down:\nopen a case now"
c -> o
c -> a -> s
```

## See also

- [ONTAP](../ontap/index.md)
- [SnapMirror](../snapmirror/index.md)
