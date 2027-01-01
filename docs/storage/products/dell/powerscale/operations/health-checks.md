---
tags:
  - dell
  - operations
description: "Dell PowerScale OneFS health checks: a read-only routine for cluster status, drives, events, capacity, quotas, jobs, SyncIQ and network, using commands from Dell's OneFS 9.13 guides."
---
# PowerScale — Health Checks

<div class="kb-summary">
A read-only PowerScale (OneFS 9.13) health-check routine using isi commands from Dell's OneFS CLI Command Reference: cluster and node status, drives, events, capacity and quotas, jobs, SyncIQ and network.

*Applies to: PowerScale (Isilon) 9.x*
</div>

## Before you begin

<!-- b1-ps -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "isi status"
n_b: "Drives"
n_c: "Events"
n_d: "Capacity\nand quotas"
n_e: "Jobs"
n_f: "SyncIQ"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
n_e -> n_f
```
Every command here only reads information, and is in Dell's **PowerScale OneFS 9.13 CLI Command Reference**. Nothing was
run on a real cluster. A command that returns nothing or an error isn't a pass: find out why.

## Run This Routine

1. **Cluster and nodes:** `isi status`. Every node should be present and healthy.
2. **Drives:** `isi devices drive list --node-lnn all`. Dell's guide says healthy drives show `[HEALTHY]`.
3. **Events:** `isi event groups list`. Find out about every open event group.
4. **Capacity:** `isi storagepool list` and `isi storagepool health`. Compare with your normal levels.
5. **Quotas:** `isi quota quotas list --exceeded`.
6. **Jobs:** `isi job status`. Note failed or paused jobs, and anything running much longer than usual.
7. **SyncIQ:** `isi sync policies list` and `isi sync reports list`. Check the last run of each policy.
8. **Network and authentication:** `isi network pools list` and `isi auth status`.
9. **Support connection and backup:** check that Dell can receive alerts and that backups or replicas are recent.

## Run the Checks Together

```bash
# Read-only. Run on any node as a user allowed to view these settings.
for c in "isi status" "isi event groups list" "isi storagepool health" \
         "isi quota quotas list --exceeded" "isi job status" "isi sync policies list"; do
  echo "== $c"
  $c || echo "CHECK FAILED: $c didn't work"
done
```

```text title="Expected output"
Each command's output follows its "== " line. Read all of it. Any "CHECK FAILED" line means that check didn't run.
```

## If You Find a Problem

Use [Diagnostics](../troubleshooting/diagnostics.md) and [Common Issues](../troubleshooting/common-issues.md). Don't make
changes to clear a check without an approved change.

## Verify

- Every step of the routine ran and its result is recorded
- Each problem found has an owner

---

## See also

- [Powerscale — Procedures](../procedures/)
- [Powerscale — CLI Reference](../cli-reference/)
- [Powerscale — Common Issues](../../troubleshooting/common-issues/)
