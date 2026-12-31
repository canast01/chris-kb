---
tags:
  - operations
  - vmware
description: "VMware operations: morning check, health checks before and after a change, runbooks, and where to start with a problem."
---
# VMware Operations

<div class="kb-summary">
Daily work with the VMware platform.

*Applies to: vSphere 7, 8 and 9*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="morning-health-check/">
  <strong>Morning Health Check</strong>
  <span>vCenter, hosts, vSAN and NSX. Only reads.</span>
</a>

<a class="kb-card" href="health-checks/">
  <strong>Health Checks</strong>
  <span>Before and after a change.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>Find out how much is affected first.</span>
</a>

<a class="kb-card" href="runbooks/">
  <strong>Runbooks</strong>
  <span>Incidents, planned work and regular checks.</span>
</a>

<a class="kb-card" href="faq/">
  <strong>FAQ</strong>
  <span>Short answers.</span>
</a>

</div>

## Before every change

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Health check:\nall good?"
s: "Stop. Fix it first"
b: "Backup of vCenter\nis from today?"
c: "Change ONE\nhost or cluster"
d: "Health check again"
a -> s: "no"
a -> b: "yes"
b -> c: "yes"
c -> d
```

**Never** put a host into maintenance mode while vSAN is still copying data (*resync*).
