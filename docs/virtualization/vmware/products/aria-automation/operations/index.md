---
description: "Aria Automation operations: health, start and stop order, logs, upgrades and backup, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - operations
  - vmware

---
# Aria Automation — Operations

<div class="kb-summary">
Running VMware Aria Automation day to day: checking pods and services, starting and stopping the cluster in the right order, logs and log bundles, upgrades through Aria Suite Lifecycle, and backups.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. Shell tasks need SSH or console access to an appliance as root.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Pods healthy"
n_b: "Logs forwarded"
n_c: "Upgrades via\nLifecycle"
n_d: "Backups"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Pages

- [Health Checks](health-checks.md), [Procedures](procedures.md), [Backup and Restore](backup-restore.md)
- [Install and Upgrade](install-upgrade.md), [CLI Reference](cli-reference.md), [Scripts](scripts.md), [FAQ](faq.md)
