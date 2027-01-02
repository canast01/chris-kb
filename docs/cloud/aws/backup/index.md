---
tags:
  - aws
description: "AWS Backup in plain words: plans, vaults, jobs, restore tests and reports, and how to protect backups from an attacker with administrator rights."
---
# AWS Backup

<div class="kb-summary">
AWS Backup makes and keeps backups of many AWS services from one place. Set up a plan, lock the vault, keep a copy in another account, and test restores automatically.

*Applies to: AWS Backup*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="aws-backup/"><strong>AWS Backup</strong><span>How it works, and the first setup.</span></a>
<a class="kb-card" href="backup-plans/"><strong>Backup plans</strong><span>Schedule, retention, copies and selection by tag.</span></a>
<a class="kb-card" href="backup-vaults/"><strong>Backup vaults</strong><span>Storage, keys, access and Vault Lock.</span></a>
<a class="kb-card" href="backup-jobs/"><strong>Backup jobs</strong><span>States, errors and alarms.</span></a>
<a class="kb-card" href="restore-testing/"><strong>Restore testing</strong><span>Prove that backups really work.</span></a>
<a class="kb-card" href="backup-compliance/"><strong>Backup compliance</strong><span>Controls and reports for auditors.</span></a>
</div>

## In one picture

```d2
direction: down

r: "Resources\nwith the tag\nbackup=daily"
p: "Backup plan\nwhen, how long"
v: "Vault\nsame account"
c: "Locked vault\nother account"
t: "Restore test\nevery week"
a: "Reports"

r -> p -> v -> c
v -> t -> a
```

