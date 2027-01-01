---
description: "Superna Eyeglass procedures: planned failover preparation, the failover wizard, DR rehearsal, pausing replication schedules and appliance restore, from Superna's 2.15.1 documentation."
tags:
  - dell
  - operations

---
# Superna Eyeglass — Procedures

<div class="kb-summary">
Procedures for Superna Eyeglass Disaster Recovery Edition: preparing for and running a planned failover with the failover wizard, rehearsal mode, pausing replication jobs, and restoring the appliance from backup. Steps summarize Superna's documentation.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system. A failover changes production. Follow Superna's
[failover guide](https://docs.superna.io/dellcyber/disasterrecovery/configuration/failover_guide/) for your failover
type, and have a change approval and a tested runbook.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Readiness all OK"
n_b: "Prepare\n(planning list)"
n_c: "Failover wizard"
n_d: "Check clients\nand data"
n_e: "Owner confirms"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

**Prepare a planned failover**

1. Work through the planning list in [Design Standards](../architecture/design-standards.md): runbook, support logs to
   Superna 7 days ahead, latest release, share and export counts, dual DNS delegation, SyncIQ schedules.
2. An hour before, run the SyncIQ policies so little data is left to copy.
3. Check the DR Dashboard is OK for what you'll fail over.

**Rehearse**

Use **DR Rehearsal Mode** to test failover without disrupting production.

**Run the failover**

1. Stop SMB and NFS writes, as Superna recommends.
2. Start the **Failover Wizard** in the web interface and choose the type (DFS, access zone, IP pool or SyncIQ policy).
3. Watch the job to the end, then check clients can reach their data on the target cluster.

**Pause and resume replication jobs**

```text
igls admin schedules set --id Replication --enabled false
igls admin schedules set --id Replication --enabled true
```

**Restore the appliance**

See [Backup and Restore](backup-restore.md).

## Verify

- The DR Dashboard shows the expected state after failover, and the owner confirms clients work

---

## See also

- [Superna Eyeglass — Health Checks](../health-checks/)
- [Superna Eyeglass — CLI Reference](../cli-reference/)
- [Superna Eyeglass — Common Issues](../../troubleshooting/common-issues/)
