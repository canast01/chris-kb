---
tags:
  - backup
description: "Backup and disaster recovery: Veeam, Commvault and NetBackup, restore tests, ransomware recovery, and what to do in an emergency."
---
# Backup & DR

<div class="kb-summary">
Get data back, keep it safe, and prepare for a lost site.

*Applies to: Veeam, Commvault, NetBackup and disaster recovery*
</div>

## What do you need?

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="dr-operations/runbooks/">
  <strong>A site or system is lost</strong>
  <span>Recovery steps, in the right order.</span>
</a>

<a class="kb-card" href="dr-operations/ire/">
  <strong>Ransomware</strong>
  <span>Recover in a separate, clean environment.</span>
</a>

<a class="kb-card" href="dr-operations/recovery-testing/">
  <strong>Test a restore</strong>
  <span>Prove that your backups work.</span>
</a>

</div>

## Products

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="products/veeam/">
  <strong>Veeam</strong>
  <span>Backup & Replication 13: first backup, restores, problems.</span>
</a>

<a class="kb-card" href="products/commvault/">
  <strong>Commvault</strong>
  <span>Version 11.44: first backup, restores, problems.</span>
</a>

<a class="kb-card" href="products/netbackup/">
  <strong>NetBackup</strong>
  <span>Version 11.3, now from Cohesity. With status codes.</span>
</a>

</div>

## Plan and check

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="dr-operations/">
  <strong>DR Operations</strong>
  <span>Design, tests, health checks and service levels.</span>
</a>

<a class="kb-card" href="dr-operations/backup-validation/">
  <strong>Backup Validation</strong>
  <span>Check that a backup can be used.</span>
</a>

<a class="kb-card" href="dr-operations/dr-design/">
  <strong>DR Design</strong>
  <span>Choose how fast and how much you must get back.</span>
</a>

</div>

## The 3-2-1-1-0 rule

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "3 copies\nof the data"
b: "2 kinds of storage"
c: "1 copy at\nanother place"
d: "1 copy that nobody\ncan change or delete"
e: "0 errors in\nthe restore test"
a -> b -> c -> d -> e
```

**A backup that was never restored is only a hope.** Test at least one restore every month.
