---
description: "Aria Operations for Networks 6.14 operations: CLI, infrastructure health, backups and upgrades, from Broadcom's documentation."
tags:
  - aria-networks
  - operations
  - vmware

---
# Aria Operations for Networks — Operations

<div class="kb-summary">
Running Aria Operations for Networks 6.14: the consoleuser CLI on each VM (show-service-status, services, disk-usage, support-bundle), the Settings > Infrastructure and Support pages, configuration backups and offline upgrades.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "consoleuser CLI"
n_b: "show-service-status"
n_u: "Settings > Infrastructure\nand Support"
n_h: "Health, collectors,\nsupport"
n_a -> n_b
n_u -> n_h
```

## Pages

- [Health Checks](health-checks.md), [Procedures](procedures.md), [Backup and Restore](backup-restore.md)
- [Install and Upgrade](install-upgrade.md), [CLI Reference](cli-reference.md), [Scripts](scripts.md), [FAQ](faq.md)
