---
tags:
  - netapp
  - operations
description: "SnapMirror operations: health checks, create, update and fail over, copy a storage VM, active sync, object storage and restore."
---
# NetApp SnapMirror — Operations

<div class="kb-summary">
Daily work with SnapMirror, and the steps for a failover.

*Applies to: SnapMirror in ONTAP 9*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="health-checks/">
  <strong>Health Checks</strong>
  <span>State, delay and missing relationships.</span>
</a>

<a class="kb-card" href="procedures/">
  <strong>Procedures</strong>
  <span>Create, update, pause, fail over, go back.</span>
</a>

<a class="kb-card" href="svm-dr/">
  <strong>Storage VM Recovery</strong>
  <span>Copy a full SVM, switch to the copy, and go back.</span>
</a>

<a class="kb-card" href="active-sync/">
  <strong>Active Sync</strong>
  <span>Two sites, automatic failover and the Mediator.</span>
</a>

<a class="kb-card" href="object-storage/">
  <strong>Cloud and S3</strong>
  <span>Volumes to object storage, and copies of S3 buckets.</span>
</a>

<a class="kb-card" href="backup-restore/">
  <strong>Restore</strong>
  <span>Get files or a full volume back from the copy.</span>
</a>

<a class="kb-card" href="common-issues/">
  <strong>Common Issues</strong>
  <span>Check problems without losing data.</span>
</a>

<a class="kb-card" href="cli-reference/">
  <strong>CLI Reference</strong>
  <span>Commands, where to run them, and their risks.</span>
</a>

<a class="kb-card" href="install-upgrade/">
  <strong>Upgrades</strong>
  <span>What to check before and after an ONTAP upgrade.</span>
</a>

<a class="kb-card" href="scripts/">
  <strong>Scripts</strong>
  <span>A check that only reads.</span>
</a>

<a class="kb-card" href="faq/">
  <strong>FAQ</strong>
  <span>Short answers.</span>
</a>

</div>

## Which page do you need?

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "What happened?"
a: "The main site is lost"
b: "Files were deleted"
c: "The copy is late\nor unhealthy"
p: "Procedures, or\nStorage VM Recovery"
r: "Restore"
i: "Common Issues"
q -> a -> p
q -> b -> r
q -> c -> i
```

!!! danger "Check the direction before every resync"
    `snapmirror resync` **throws away newer data at the destination.** With source and destination mixed up, you lose the good copy.
