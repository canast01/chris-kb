---
description: "Aria Operations backup and restore: whole-cluster VM backups, offline backups, no quiescing, restore rules and Site Recovery Manager DR, from Broadcom's 8.18 documentation."
tags:
  - aria-operations
  - operations
  - vmware
---
# Aria Operations — Backup and Restore

<div class="kb-summary">
Backing up and restoring VMware Aria Operations following Broadcom's best practices: back up the whole cluster at the same time, ideally offline, without quiescing, and use Site Recovery Manager for disaster recovery.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. Aria Operations has no built-in backup feature; you back up its VMs with your backup tool. Earlier versions
of this page described a backup API that isn't in Broadcom's guide; it's been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Quiet period"
n_b: "Take cluster\noffline"
n_c: "Back up all nodes\nat the same time"
n_d: "Bring online"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Backup

- Back up during quiet periods, outside the 2:00 am, 6:00 pm and 9:00 am internal jobs.
- Take the cluster offline first if you can. If it stays online, don't quiesce the file system.
- Back up the whole cluster (primary, replica, data, witness and cloud proxies), all VMDKs, starting at the same time.
- Use resolvable host names and static IP addresses for every node.

## Restore

- When restoring to the same infrastructure, power off and delete the existing cluster first.
- Remove cloud proxies that are down and add replacements.
- If IP addresses change, change them before bringing the cluster online.
- Restoring only part of a cluster isn't supported.

## Disaster Recovery

Site Recovery Manager is the only supported DR tool. Test recovery plans and clean up after tests.

---

## See also

- [Aria Operations Procedures](../procedures/)
- [Aria Operations Common Issues](../../troubleshooting/common-issues/)
- [Aria Operations Health Checks](../health-checks/)
