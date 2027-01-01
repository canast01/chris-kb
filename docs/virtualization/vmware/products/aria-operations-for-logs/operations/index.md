---
description: "Aria Operations for Logs operations: health, disk space, inactive hosts, retention, upgrades and backups, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - operations
  - vmware

---
# Aria Operations for Logs — Operations

<div class="kb-summary">
Running VMware Aria Operations for Logs day to day: checking cluster and resource health, watching disk space and inactive hosts, managing retention, and the pages for upgrades, backups and cluster changes.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system. Most tasks use the web interface as a Super Admin user, or a role with the right permissions.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Cluster nodes\nconnected"
n_b: "System Monitor\nresources"
n_c: "Hosts still\nsending"
n_d: "Retention and\narchive OK"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Routine

1. **Management > Cluster**: every node connected, and the ILB address active.
2. **Management > System Monitor**: CPU, memory, IOPS and storage for each node.
3. **Management > Hosts**: hosts are still sending. Set a system notification for inactive hosts.
4. Index partitions and archiving work as planned; the NFS archive has free space.

## Pages

- [Health Checks](health-checks.md), [Procedures](procedures.md), [Backup and Restore](backup-restore.md)
- [Install and Upgrade](install-upgrade.md), [CLI Reference](cli-reference.md), [Scripts](scripts.md), [FAQ](faq.md)
