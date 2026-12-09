---
tags:
  - dell
  - operations
description: "Dell VPLEX backup and recovery: meta-volume backups, configuration records, collect-diagnostics, and checks after director, WAN or site failures, from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — Backup & Restore

<div class="kb-summary">
What to back up on Dell VPLEX and how recovery works: meta-volume backups with configuration metadata-backup, saved records of views, groups and devices, diagnostics for Dell, and the documented checks after a director, link or site failure, from Dell's GeoSynchrony 6.2 SP2 CLI guide.

*Applies to: VPLEX*
</div>

![Dell VPLEX — Backup & Restore](../../../../../assets/storage-dell-vplex-operations-backup-restore.svg)

## Before you begin

Commands come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). They
weren't run on a real system. VPLEX doesn't back up host data: the back-end arrays and your backup software do
that. This page covers the VPLEX configuration.

## What to Back Up

| Item | How (from the CLI guide) | When |
|---|---|---|
| Meta-volume (the VPLEX configuration) | `configuration metadata-backup` selects the backup volumes and creates the first backup; `meta-volume backup` backs up to chosen volumes | Set up at installation; check before every change |
| Storage views | Save the output of `export storage-view summary` and `ll /clusters/cluster-1/exports/storage-views` | Before changes, and regularly |
| Consistency groups | Save `consistency-group summary` and `ll /clusters/cluster-1/consistency-groups` | Before changes, and regularly |
| Distributed devices (Metro) | Save `ds summary` and `ll /distributed-storage/distributed-devices` | Before changes, and regularly |
| Versions | Save `version -a` | Before upgrades |

Dell's guide says each meta-volume backup volume must be at least as large as the active meta-volume, currently 78 GB
per storage volume.

## Diagnostics for Dell Support

Run `collect-diagnostics` **only when Dell Support asks**. It writes a base file and a larger extended file to
`/diag/collect-diagnostics-out` on the management server. Send them only through your Dell case.

## Recovery Scenarios

**Director failure:** check `ll /engines/*/directors` and `cluster status`, and open a Dell case. Director
replacement follows Dell's procedures (SolVe Desktop).

**Inter-cluster link outage (Metro):** what happens depends on the detach rules and Cluster Witness. If I/O stops and
someone must choose a winner, follow [Procedures](procedures.md#metro-inter-cluster-link-outage): the winner keeps its
writes, and the losing cluster's changes during the outage are discarded.

**After a site or link comes back:** the losing cluster may wait in **requires-resume-at-loser**. Stop its
applications, then run `consistency-group resume-at-loser`, and watch `rebuild status` until the resync finishes.

## Verify

- `health-check` shows no errors and `cluster status` shows **ok** at every cluster
- `consistency-group summary` shows no suspended groups, and `rebuild status` shows no unexpected rebuilds
- Hosts have all their paths (`multipath -ll` or your multipathing tool)
- The application owners confirm their systems work

---

## See also

- [Vplex — Procedures](../procedures/)
- [Vplex — Health Checks](../health-checks/)
- [Vplex — Common Issues](../../troubleshooting/common-issues/)
