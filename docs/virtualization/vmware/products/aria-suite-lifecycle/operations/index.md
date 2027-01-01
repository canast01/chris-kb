---
description: "Aria Suite Lifecycle operations: requests, notifications, inventory sync, Locker, upgrades and day-2 actions, from Broadcom's 8.18 documentation."
tags:
  - aria-lcm
  - operations
  - vmware

---
# Aria Suite Lifecycle — Operations

<div class="kb-summary">
Running VMware Aria Suite Lifecycle day to day: watching requests and notifications, keeping environments in sync, managing the Locker, and the pages for upgrades, patches and day-2 actions.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. Sign in as admin@local or a user with the LCM Cloud Admin role.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Requests:\nno failures"
n_b: "Notifications"
n_c: "Environments\nin sync"
n_d: "Locker: certs\nand passwords valid"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Routine

1. **Requests**: no failed or stuck requests.
2. **Notifications**: certificate expiry, patch and health notices.
3. **Environments**: run an inventory sync after changes made outside Lifecycle.
4. **Locker**: certificates aren't close to expiry; passwords are current.

## Pages

- [Health Checks](health-checks.md), [Procedures](procedures.md), [Backup and Restore](backup-restore.md)
- [Install and Upgrade](install-upgrade.md), [CLI Reference](cli-reference.md), [Scripts](scripts.md), [FAQ](faq.md)
