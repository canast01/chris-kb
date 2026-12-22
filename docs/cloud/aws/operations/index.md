---
tags:
  - aws
  - operations
description: "Run AWS day to day: what to do daily, weekly and monthly, and how to prepare, carry out and check a change."
---
# AWS Operations

<div class="kb-summary">
A calendar for the regular work, and a short list for every change. Most of it can run by itself, so that people only look at what's wrong.

*Applies to: AWS*
</div>

```d2
direction: right

p: "Prepare\nbackup, way back, time"
c: "Change\none thing at a time"
v: "Check\nalarms, targets, users"
d: "Done\nticket, Terraform"
b: "Go back"

p -> c -> v
v -> d: "good"
v -> b: "bad"
```

## Calendar

| When | What |
|---|---|
| Daily | [Health check](health-checks/index.md), failed [backups](../backup/backup-jobs/index.md), new findings with a high severity |
| Weekly | [Cost anomalies](../cost/cost-anomaly-detection/index.md), [AWS Health](../monitoring/aws-health/index.md) for planned maintenance |
| Monthly | [Patches](../compute/patch-manager/index.md), bill and [unused resources](../cost/index.md) |
| Every three months | [Restore test](../backup/restore-testing/index.md), emergency access, versions that end soon |
| Twice a year | [Permission review](../identity/permission-review/index.md), quotas |

## Before a change

- [ ] Right account and Region
- [ ] Snapshot or backup exists, and it's **finished**
- [ ] The way back is written down, with the time it needs
- [ ] The affected people know about it
- [ ] The change is in Terraform or CloudFormation, not only in the console
- [ ] Nobody else changes the same system

## After a change

- [ ] No alarm is red
- [ ] Targets behind the load balancer are healthy
- [ ] A **user** has tested it
- [ ] The snapshot has a date for its deletion
- [ ] The ticket says what was done

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="procedures/"><strong>Procedures</strong><span>Step by step: servers, disks, networks and alarms.</span></a>
<a class="kb-card" href="health-checks/"><strong>Health checks</strong><span>The daily routine with commands.</span></a>
<a class="kb-card" href="install-upgrade/"><strong>Upgrades</strong><span>EKS, Lambda, RDS and old systems.</span></a>
<a class="kb-card" href="backup-restore/"><strong>Backup and restore</strong><span>Get back a server, database or file.</span></a>
<a class="kb-card" href="cli-reference/"><strong>Daily commands</strong><span>The commands you need most often.</span></a>
<a class="kb-card" href="scripts/"><strong>Scripts</strong><span>Daily report, old keys, all Regions.</span></a>
<a class="kb-card" href="faq/"><strong>Questions</strong><span>Short answers.</span></a>
</div>
