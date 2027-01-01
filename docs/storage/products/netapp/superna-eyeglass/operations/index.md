---
description: "Superna Eyeglass operations: DR readiness, configuration replication, appliance backups and igls status commands, from Superna's 2.15.1 documentation."
tags:
  - dell
  - operations

---
# Superna Eyeglass — Operations

<div class="kb-summary">
Running Superna Eyeglass Disaster Recovery Edition day to day: watching DR readiness, keeping configuration replication running, backing up the appliance, and the read-only igls commands for checking it.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system. Sign in to the web interface with Chrome, or over SSH for igls commands.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Appliance healthy"
n_b: "DR Dashboard\nall OK"
n_c: "Replication jobs\nrunning"
n_d: "Backups kept"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Daily

1. `igls admin health` returns `{"success": true}`.
2. The DR Dashboard shows OK for each policy or zone you protect. Fix Warnings and Errors before you need to fail over.
3. Replication job schedules are enabled: `igls admin schedules`.
4. If you use Runbook Robot, last night's test failover passed.

## Weekly

- A daily backup exists in `/opt/superna/var/backup` (Eyeglass keeps 7 days). Copy one off the appliance.

## Pages

- [Health Checks](health-checks.md), [Procedures](procedures.md), [Backup and Restore](backup-restore.md)
- [Install and Upgrade](install-upgrade.md), [CLI Reference](cli-reference.md), [Scripts](scripts.md), [FAQ](faq.md)
